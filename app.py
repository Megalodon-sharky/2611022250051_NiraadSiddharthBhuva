"""Online Quiz Portal: a web app built only with the Python standard library.

Run:   python app.py           then open http://localhost:8000
       python app.py 8080      to use another port
"""
import html
import json
import math
import mimetypes
import re
import secrets
import sqlite3
import sys
import time
import traceback
from datetime import datetime
from http import HTTPStatus
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs, urlsplit

import db
import scoring

ROOT = Path(__file__).parent
TEMPLATES = ROOT / "templates"
STATIC = ROOT / "static"

MAX_FAILED_LOGINS = 3
LOCK_SECONDS = 5 * 60

# ponytail: in-memory stores; restarting the server logs everyone out and clears blocks.
SESSIONS = {}       # session id -> {"id", "username", "name", "role"}
FAILED_LOGINS = {}  # username -> (failed attempts in a row, blocked-until timestamp)

NOTICES = {  # ?msg=... codes shown on the login page
    "login-required": "Please log in to continue.",
    "logged-out": "You have been logged out.",
}

SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "same-origin",
    "Cache-Control": "no-store",  # after logout, Back cannot show cached pages
}

# Routing table: method, path pattern, handler method, login required
ROUTES = [
    ("GET", r"/", "home", False),
    ("GET", r"/login", "login_page", False),
    ("POST", r"/login", "login", False),
    ("POST", r"/logout", "logout", True),
    ("GET", r"/quizzes", "quiz_list", True),
    ("GET", r"/quiz/(\d+)", "quiz_page", True),
    ("POST", r"/quiz/(\d+)", "submit_quiz", True),
    ("GET", r"/result/(\d+)", "result_page", True),
    ("GET", r"/dashboard", "dashboard", True),
]


# ---------- templates ----------

class Html(str):
    """Text that is already safe HTML, so fill() inserts it without escaping."""


def fill(text, values):
    """Substitute $placeholders; every value that is not Html gets HTML-escaped."""
    safe = {key: v if isinstance(v, Html) else html.escape(str(v)) for key, v in values.items()}
    return Html(Template(text).substitute(safe))


def render(template, /, **values):
    """Render a page template from templates/<template>."""
    return fill((TEMPLATES / template).read_text(encoding="utf-8"), values)


def snippet(block, /, **values):
    """Render one named block from templates/snippets.html (blocks start with <!-- block -->)."""
    parts = re.split(r"^<!-- (\w+) -->$", (TEMPLATES / "snippets.html").read_text(encoding="utf-8"),
                     flags=re.M)
    blocks = dict(zip(parts[1::2], parts[2::2]))
    return fill(blocks[block].strip(), values)


def snippets(block, rows):
    """Render a block once per row of values and join the results."""
    return Html("".join(snippet(block, **row) for row in rows))


# ---------- formatting ----------

def signed(number):
    """Format marks with an explicit sign and a true minus: +12, −1, 0."""
    return f"{number:+d}".replace("-", "−") if number else "0"


def readable_time(stamp):
    """'2026-11-28 10:19:36' as stored by SQLite -> '28 Nov 2026, 10:19'."""
    when = datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S")
    return f"{when.day} {when:%b %Y, %H:%M}"


def grade_view(score, total):
    """Template values shared by every place that shows a score and grade."""
    percent, letter = scoring.grade(score, total)
    return {"score": score, "total": total, "percent": f"{percent:g}",
            "grade": letter, "grade_class": letter.lower()}


def marked_sheet(questions, answers):
    """One row per question: the student's bubble, the answer key and the marks earned."""
    rows = []
    for number, question in enumerate(questions, start=1):
        key = question["answer"]
        chosen = answers.get(str(question["id"]), "")
        if chosen == key:
            verdict, marks, note = "correct", scoring.MARKS_CORRECT, f"Correct ({key})"
        elif chosen:
            verdict, marks, note = "wrong", scoring.MARKS_WRONG, f"You chose {chosen}; the answer is {key}"
        else:
            verdict, marks, note = "unanswered", 0, f"Not answered; the answer is {key}"
        bubbles = snippets("mark_bubble", [
            {"letter": letter, "state": "picked" if letter == chosen else "key" if letter == key else "blank"}
            for letter in "ABCD"])
        rows.append({"number": number, "text": question["text"], "bubbles": bubbles,
                     "verdict": verdict, "note": note, "marks": signed(marks)})
    return rows


# ---------- request handling ----------

class QuizHandler(BaseHTTPRequestHandler):
    """Matches each request against ROUTES and calls the handler method."""

    server_version = "QuizPortal/1.0"

    def do_GET(self):
        self.dispatch("GET")

    def do_POST(self):
        self.dispatch("POST")

    def dispatch(self, method):
        url = urlsplit(self.path)
        self.query = parse_qs(url.query)
        self.user = None
        try:
            if method == "GET" and url.path.startswith("/static/"):
                return self.send_static(url.path.removeprefix("/static/"))
            self.user = SESSIONS.get(self.session_id())
            for route_method, pattern, handler, needs_login in ROUTES:
                match = re.fullmatch(pattern, url.path)
                if match and route_method == method:
                    if needs_login and not self.user:
                        return self.redirect("/login?msg=login-required")
                    return getattr(self, handler)(*match.groups())
            self.send_error_page(HTTPStatus.NOT_FOUND, "Page not found",
                                 "That address doesn't exist. Use the menu to get back.")
        except Exception:  # log it, answer 500, keep the server running
            traceback.print_exc()
            self.send_error(HTTPStatus.INTERNAL_SERVER_ERROR, "Something went wrong. Go back and try again.")

    # --- sessions and login ---

    def session_id(self):
        try:
            cookie = SimpleCookie(self.headers.get("Cookie", ""))
        except CookieError:
            return None
        return cookie["sid"].value if "sid" in cookie else None

    def home(self):
        self.redirect("/quizzes" if self.user else "/login")

    def login_page(self, error="", username="", status=HTTPStatus.OK):
        if self.user and not error:
            return self.redirect("/quizzes")
        notice = NOTICES.get(self.query.get("msg", [""])[0])
        if error:
            alert = snippet("alert", kind="error", role="alert", message=error)
        else:
            alert = snippet("alert", kind="info", role="status", message=notice) if notice else ""
        self.send_page("Log in", render("login.html", alert=alert, username=username), status)

    def login(self):
        form = self.read_form()
        username = form.get("username", "").strip().lower()
        failures, blocked_until = FAILED_LOGINS.get(username, (0, 0))
        if blocked_until > time.time():
            minutes = math.ceil((blocked_until - time.time()) / 60)
            return self.login_page(
                f"Too many failed attempts. Login for this account is blocked for "
                f"{minutes} more minute{'s' if minutes != 1 else ''}.",
                username, HTTPStatus.TOO_MANY_REQUESTS)

        user = db.get_user(username)
        if user and db.check_password(user, form.get("password", "")):
            FAILED_LOGINS.pop(username, None)
            sid = secrets.token_urlsafe(32)  # new random id at every login
            SESSIONS[sid] = {"id": user["id"], "username": user["username"],
                             "name": user["full_name"], "role": user["role"]}
            # ponytail: SameSite=Lax is the CSRF guard; add per-form tokens if the app goes public.
            return self.redirect("/quizzes", f"sid={sid}; HttpOnly; SameSite=Lax; Path=/")

        failures += 1
        if failures >= MAX_FAILED_LOGINS:
            FAILED_LOGINS[username] = (0, time.time() + LOCK_SECONDS)
            return self.login_page(
                f"{MAX_FAILED_LOGINS} failed attempts. Login for this account is blocked "
                f"for {LOCK_SECONDS // 60} minutes.", username, HTTPStatus.TOO_MANY_REQUESTS)
        FAILED_LOGINS[username] = (failures, 0)
        left = MAX_FAILED_LOGINS - failures
        self.login_page(f"Wrong username or password. {left} attempt{'s' if left > 1 else ''} "
                        f"left before login is blocked.", username, HTTPStatus.UNAUTHORIZED)

    def logout(self):
        SESSIONS.pop(self.session_id(), None)
        self.redirect("/login?msg=logged-out", "sid=; Max-Age=0; HttpOnly; SameSite=Lax; Path=/")

    # --- quizzes ---

    def quiz_list(self):
        is_teacher = self.user["role"] == "teacher"
        rows = []
        for quiz in db.list_quizzes(self.user["id"]):
            if is_teacher:
                status = snippet("status_teacher")
            elif quiz["attempted"]:
                status = snippet("status_attempted", id=quiz["id"], title=quiz["title"])
            else:
                status = snippet("status_open", id=quiz["id"], title=quiz["title"])
            rows.append({"title": quiz["title"], "questions": quiz["questions"],
                         "marks": quiz["questions"] * scoring.MARKS_CORRECT, "status": status})
        intro = snippet("intro_teacher" if is_teacher else "intro_student")
        self.send_page("Quizzes", render("quizzes.html", intro=intro, rows=snippets("quiz_row", rows)))

    def open_quiz(self, quiz_id):
        """Return (quiz, questions) when this student may attempt it; otherwise respond."""
        if self.user["role"] != "student":
            self.send_error_page(HTTPStatus.FORBIDDEN, "Teachers can't attempt quizzes",
                                 "Quizzes are for students. Every student's score is on the Dashboard.",
                                 ("/dashboard", "Open the Dashboard"))
            return None
        quiz, questions = db.get_quiz(int(quiz_id))
        if not quiz:
            self.send_error_page(HTTPStatus.NOT_FOUND, "Quiz not found",
                                 "Pick a quiz from the Quizzes page.", ("/quizzes", "Back to quizzes"))
            return None
        if db.get_attempt(self.user["id"], quiz["id"]):
            self.redirect(f"/result/{quiz['id']}")  # one attempt per quiz
            return None
        return quiz, questions

    def quiz_page(self, quiz_id, error="", status=HTTPStatus.OK):
        opened = self.open_quiz(quiz_id)
        if not opened:
            return
        quiz, questions = opened
        blocks = [{"number": number, "qid": q["id"], "text": q["text"],
                   "options": snippets("option", [{"qid": q["id"], "key": key,
                                                   "text": q[f"option_{key.lower()}"]}
                                                  for key in "ABCD"])}
                  for number, q in enumerate(questions, start=1)]
        alert = snippet("alert", kind="error", role="alert", message=error) if error else ""
        self.send_page(quiz["title"], render(
            "quiz.html", id=quiz["id"], title=quiz["title"], count=len(questions),
            total=len(questions) * scoring.MARKS_CORRECT, alert=alert,
            questions=snippets("question", blocks)), status)

    def submit_quiz(self, quiz_id):
        opened = self.open_quiz(quiz_id)
        if not opened:
            return
        quiz, questions = opened
        form = self.read_form()
        responses = {q["id"]: form.get(f"q{q['id']}") for q in questions}
        responses = {qid: choice for qid, choice in responses.items() if choice in ("A", "B", "C", "D")}
        if not responses:
            return self.quiz_page(quiz_id, "Answer at least one question before submitting.",
                                  HTTPStatus.BAD_REQUEST)
        result = scoring.score_answers({q["id"]: q["answer"] for q in questions}, responses)
        try:
            db.save_attempt(self.user["id"], quiz["id"], result, responses)
        except sqlite3.IntegrityError:
            pass  # double submit: the first attempt stands
        self.redirect(f"/result/{quiz['id']}")

    def result_page(self, quiz_id):
        attempt = db.get_attempt(self.user["id"], int(quiz_id))
        if not attempt:
            return self.send_error_page(HTTPStatus.NOT_FOUND, "No result yet",
                                        "You haven't attempted this quiz.", ("/quizzes", "Back to quizzes"))
        _, questions = db.get_quiz(attempt["quiz_id"])
        view = grade_view(attempt["score"], attempt["total"])
        correct_marks = attempt["correct"] * scoring.MARKS_CORRECT
        wrong_marks = attempt["wrong"] * scoring.MARKS_WRONG
        grade_bubbles = snippets("grade_bubble", [
            {"letter": letter, "state": f"earned grade-bubble--{letter.lower()}" if letter == view["grade"] else ""}
            for letter in ("A", "B", "C", "Fail")])
        self.send_page(f"Result: {attempt['title']}", render(
            "result.html", title=attempt["title"], taken_at=readable_time(attempt["taken_at"]),
            correct=attempt["correct"], wrong=attempt["wrong"], unanswered=attempt["unanswered"],
            correct_marks=signed(correct_marks), wrong_marks=signed(wrong_marks),
            raw=signed(correct_marks + wrong_marks),  # can be negative; score is floored at 0
            grade_bubbles=grade_bubbles,
            marked_rows=snippets("marked_row", marked_sheet(questions, json.loads(attempt["answers"]))),
            **view))

    # --- dashboards ---

    def dashboard(self):
        if self.user["role"] == "teacher":
            return self.teacher_dashboard()
        attempts = db.student_attempts(self.user["id"])
        rows = [{"quiz_id": a["quiz_id"], "title": a["title"], "taken_at": readable_time(a["taken_at"]),
                 "correct": a["correct"], "wrong": a["wrong"], "unanswered": a["unanswered"],
                 **grade_view(a["score"], a["total"])} for a in attempts]
        body = snippets("attempt_row", rows) if rows else snippet("no_attempts")
        self.send_page("My dashboard", render(
            "student_dashboard.html", rows=body, attempted=len(rows),
            quizzes=len(db.list_quizzes())))

    def teacher_dashboard(self):
        students, quizzes, attempts = db.score_sheet()
        heads = snippets("sheet_head", [{"title": q["title"],
                                         "total": q["questions"] * scoring.MARKS_CORRECT}
                                        for q in quizzes])
        rows = []
        for student in students:
            cells = []
            for quiz in quizzes:
                attempt = attempts.get((student["id"], quiz["id"]))
                cells.append(snippet("sheet_cell", **grade_view(attempt["score"], attempt["total"]))
                             if attempt else snippet("sheet_empty"))
            rows.append({"name": student["full_name"], "username": student["username"],
                         "cells": Html("".join(cells))})
        self.send_page("Teacher dashboard", render(
            "teacher_dashboard.html", heads=heads, rows=snippets("sheet_row", rows),
            students=len(students), submitted=len(attempts)))

    # --- responses ---

    def send_page(self, title, body, status=HTTPStatus.OK):
        """Wrap a page body in base.html (with the menu when logged in) and send it."""
        nav = ""
        if self.user:
            on_dashboard = urlsplit(self.path).path == "/dashboard"
            current = Html(' aria-current="page"')
            nav = snippet("nav", name=self.user["name"], role=self.user["role"].title(),
                          quizzes_current="" if on_dashboard else current,
                          dashboard_current=current if on_dashboard else "")
        self.send_bytes(render("base.html", title=title, nav=nav, body=body).encode("utf-8"),
                        "text/html; charset=utf-8", status, SECURITY_HEADERS)

    def send_error_page(self, status, heading, message, action=("/", "Go to the start page")):
        href, label = action
        self.send_page(heading, render("error.html", heading=heading, message=message,
                                       action_href=href, action_label=label), status)

    def send_static(self, name):
        file = (STATIC / name).resolve()
        if file.parent != STATIC.resolve() or not file.is_file():  # blocks ../ tricks
            return self.send_error_page(HTTPStatus.NOT_FOUND, "Page not found",
                                        "That address doesn't exist.")
        self.send_bytes(file.read_bytes(),
                        mimetypes.guess_type(file.name)[0] or "application/octet-stream")

    def send_bytes(self, data, content_type, status=HTTPStatus.OK, headers=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    def redirect(self, location, cookie=None):
        """303 See Other, so a refresh after a form post never re-submits it."""
        self.send_response(HTTPStatus.SEE_OTHER)
        self.send_header("Location", location)
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def read_form(self):
        """Parse a urlencoded form body into {field: first value}."""
        try:
            length = min(int(self.headers.get("Content-Length") or 0), 100_000)
        except ValueError:
            length = 0
        body = self.rfile.read(length).decode("utf-8", "replace")
        return {key: values[0] for key, values in parse_qs(body).items()}


def make_server(port):
    """Threaded server on localhost; port 0 picks any free port (used by the tests)."""
    return ThreadingHTTPServer(("127.0.0.1", port), QuizHandler)


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    db.init_db()
    server = make_server(port)
    print(f"Online Quiz Portal running at http://localhost:{port}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
