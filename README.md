# Online Quiz Portal

A web app for short online quizzes, written with **only the Python standard library**.
Students log in, attempt multiple-choice quizzes once each, and get their score and grade
calculated automatically. The teacher sees every student's score for each quiz.

MCA Semester I end-semester exam (Set C), course E1CAB603 Mastering Python: From Basics to Advanced.
Niraad Siddharth Bhuva, Reg. No. 2611022250051.

![Result page with the marked answer sheet](screenshots/06_result.png)

## Run it

Python 3.10 or newer, nothing to install.

```
python app.py
```

Open http://localhost:8000. The database (`quiz.db`) and the demo data are created on the
first run. Use `python app.py 8080` to pick another port, and delete `quiz.db` to start fresh.

| Role    | Username  | Password     |
|---------|-----------|--------------|
| Teacher | `teacher` | `teacher123` |
| Student | `aarav`   | `aarav123`   |
| Student | `diya`    | `diya123`    |
| Student | `kabir`   | `kabir123`   |

## Requirements and where they live

| Exam requirement | How the app meets it | Code |
|---|---|---|
| Login and session | Username and password with an error for wrong details. Three failed tries block that username for 5 minutes. Every page except login needs a session, and Logout deletes it. | `app.py`: `login`, `logout`, `dispatch` |
| Quiz list | A table of quiz title, number of questions and total marks. Quizzes already attempted show **Attempted**. | `app.py`: `quiz_list`; `db.py`: `list_quizzes` |
| Attempting a quiz | MCQs shown as answer bubbles. One attempt per quiz, checked in code and by `UNIQUE(user_id, quiz_id)` in the database. A submission with every question unanswered is refused. | `app.py`: `open_quiz`, `submit_quiz` |
| Scoring and result | +4 correct, -1 wrong, 0 unanswered, never below 0. Grade A (80% and above), B (60 to 79%), C (40 to 59%), Fail (below 40%). The result page shows the working and a marked answer sheet. | `scoring.py`; `app.py`: `result_page` |
| Dashboards | Students see every past attempt with score and grade. The teacher sees a student-by-quiz score sheet and gets a 403 page on any quiz. | `app.py`: `dashboard`, `teacher_dashboard` |
| Code quality | Small modules with docstrings, HTML kept in `templates/`, CSS in `static/`, and 15 automated tests. | whole project |

## Project layout

```
app.py          HTTP server: routing table, sessions, login lockout, page handlers
db.py           SQLite schema, demo data, password hashing and queries
scoring.py      Marking and grading rules (pure functions)
test_app.py     unittest suite: scoring rules and full HTTP flows
templates/      Page templates (string.Template) and snippets.html for small repeated blocks
static/         style.css and favicon.svg
screenshots/    Screens of the working app
```

## How it works

- `http.server.ThreadingHTTPServer` serves every request. `QuizHandler.dispatch` matches the
  path against the `ROUTES` table and sends anyone without a session to the login page.
- Pages are `string.Template` files. Every value is HTML-escaped unless it is already-rendered HTML,
  so quiz text or user input cannot inject markup.
- Passwords are stored as salted PBKDF2-SHA256 hashes and compared with `hmac.compare_digest`.
- A login creates a random session id (`secrets.token_urlsafe`) in an HttpOnly, SameSite=Lax cookie.
  Logout removes the session on the server and expires the cookie. Pages are sent with
  `Cache-Control: no-store`, so the Back button cannot show them after logout.
- All SQL uses `?` placeholders. `/static/` only serves files inside the `static` folder.

## Tests

```
python -m unittest -v
```

The suite checks every scoring and grade boundary, then drives the real server on a random port
with a throwaway database: login errors and the 3-try block, logout, the quiz table, the blank-submission
rule, single attempts, the teacher's restrictions and both dashboards.

## Screenshots

| | |
|---|---|
| ![Login](screenshots/01_login.png) | ![Blocked after three tries](screenshots/10_login_blocked.png) |
| ![Quiz list](screenshots/03_student_quiz_list.png) | ![Answer sheet](screenshots/04_quiz_attempt.png) |
| ![Student dashboard](screenshots/07_student_dashboard.png) | ![Teacher dashboard](screenshots/12_teacher_dashboard.png) |
