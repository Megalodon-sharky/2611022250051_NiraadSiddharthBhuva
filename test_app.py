"""Tests for the Online Quiz Portal (standard library only).

Run from the project folder:   python -m unittest -v
"""
import http.cookiejar
import re
import tempfile
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import app
import db
from scoring import grade, score_answers


class ScoringRulesTest(unittest.TestCase):
    """+4 correct, -1 wrong, 0 unanswered, never below 0, grade bands."""

    KEY = {1: "A", 2: "B", 3: "C", 4: "D", 5: "A"}

    def test_mixed_answers(self):
        result = score_answers(self.KEY, {1: "A", 2: "B", 3: "D", 4: ""})
        self.assertEqual((result["correct"], result["wrong"], result["unanswered"]), (2, 1, 2))
        self.assertEqual(result["score"], 2 * 4 - 1)
        self.assertEqual(result["total"], 20)

    def test_score_never_below_zero(self):
        result = score_answers(self.KEY, {1: "B", 2: "C", 3: "D"})  # 3 wrong = -3
        self.assertEqual(result["score"], 0)

    def test_all_correct_gets_full_marks(self):
        self.assertEqual(score_answers(self.KEY, self.KEY)["score"], 20)

    def test_grade_bands_at_every_boundary(self):
        for percent, letter in [(100, "A"), (80, "A"), (79, "B"), (60, "B"),
                                (59, "C"), (40, "C"), (39, "Fail"), (0, "Fail")]:
            with self.subTest(percent=percent):
                self.assertEqual(grade(percent, 100), (percent, letter))

    def test_grade_is_not_rounded_up(self):
        self.assertEqual(grade(19, 24)[1], "B")  # 79.17% is still a B


class PortalFlowTest(unittest.TestCase):
    """Drives the real HTTP server on a random port with a throwaway database."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        db.DB_PATH = Path(cls.tmp.name) / "test.db"
        db.PBKDF2_ROUNDS = 1_000  # fast hashing, tests only
        app.QuizHandler.log_message = lambda *args: None  # keep test output quiet
        cls.server = app.make_server(0)
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.tmp.cleanup()

    def setUp(self):
        db.DB_PATH.unlink(missing_ok=True)
        db.init_db()
        app.SESSIONS.clear()
        app.FAILED_LOGINS.clear()

    def browser(self):
        """Cookie-keeping client: call(path, form=None) -> (status, final_url, html)."""
        opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

        def call(path, form=None):
            data = urllib.parse.urlencode(form).encode() if form is not None else None
            try:
                with opener.open(self.base + path, data) as res:
                    return res.status, res.geturl(), res.read().decode()
            except urllib.error.HTTPError as err:  # 4xx pages still carry HTML
                with err:
                    return err.code, err.geturl(), err.read().decode()
        return call

    def login(self, username):
        call = self.browser()
        call("/login", {"username": username, "password": username + "123"})
        return call

    @staticmethod
    def answers(questions, right=(), wrong=()):
        """Form data answering the given question indexes right or wrong."""
        form = {f"q{questions[i]['id']}": questions[i]["answer"] for i in right}
        for i in wrong:
            form[f"q{questions[i]['id']}"] = "A" if questions[i]["answer"] != "A" else "B"
        return form

    def test_pages_require_login(self):
        status, url, page = self.browser()("/quizzes")
        self.assertIn("/login", url)
        self.assertIn("Please log in", page)

    def test_wrong_password_shows_error_and_attempts_left(self):
        status, _, page = self.browser()("/login", {"username": "aarav", "password": "nope"})
        self.assertEqual(status, 401)
        self.assertIn("Wrong username or password", page)
        self.assertIn("2 attempts left", page)

    def test_login_blocked_after_three_failures(self):
        call = self.browser()
        for _ in range(3):
            status, _, page = call("/login", {"username": "aarav", "password": "nope"})
        self.assertEqual(status, 429)
        self.assertIn("blocked", page)
        status, _, _ = call("/login", {"username": "aarav", "password": "aarav123"})
        self.assertEqual(status, 429)  # even the right password waits out the block

    def test_logout_ends_the_session(self):
        call = self.login("aarav")
        status, _, page = call("/quizzes")
        self.assertEqual(status, 200)
        self.assertIn("Aarav Sharma", page)
        call("/logout", {})
        _, url, _ = call("/quizzes")
        self.assertIn("/login", url)

    def test_quiz_list_shows_questions_and_total_marks(self):
        _, _, page = self.login("aarav")("/quizzes")
        self.assertRegex(page, r"Python Basics</th>\s*<td[^>]*>5</td>\s*<td[^>]*>20</td>")

    def test_submission_with_nothing_answered_is_rejected(self):
        call = self.login("aarav")
        status, _, page = call("/quiz/1", {"q1": ""})
        self.assertEqual(status, 400)
        self.assertIn("Answer at least one question", page)
        self.assertNotIn("Attempted", call("/quizzes")[2])

    def test_scoring_attempted_badge_and_single_attempt(self):
        call = self.login("aarav")
        _, questions = db.get_quiz(1)
        _, url, page = call("/quiz/1", self.answers(questions, right=[0], wrong=[1]))
        self.assertTrue(url.endswith("/result/1"))
        self.assertIn("Fail", page)  # 4 - 1 = 3 of 20 = 15%
        self.assertIn("Marked answer sheet", page)
        self.assertIn("the answer is " + questions[1]["answer"], page)  # wrong answer gets the key
        aarav = db.get_user("aarav")["id"]
        attempt = db.get_attempt(aarav, 1)
        self.assertEqual((attempt["correct"], attempt["wrong"], attempt["unanswered"],
                          attempt["score"]), (1, 1, 3, 3))
        self.assertIn("Attempted", call("/quizzes")[2])
        # A second try (GET or POST) lands on the old result and changes nothing.
        _, url, _ = call("/quiz/1", self.answers(questions, right=range(5)))
        self.assertTrue(url.endswith("/result/1"))
        self.assertTrue(call("/quiz/1")[1].endswith("/result/1"))
        self.assertEqual(db.get_attempt(aarav, 1)["score"], 3)

    def test_teacher_cannot_attempt_but_sees_every_score(self):
        _, questions = db.get_quiz(2)
        self.login("diya")("/quiz/2", self.answers(questions, right=range(6)))
        teacher = self.login("teacher")
        self.assertEqual(teacher("/quiz/2")[0], 403)
        self.assertEqual(teacher("/quiz/2", self.answers(questions, right=[0]))[0], 403)
        _, _, page = teacher("/dashboard")
        self.assertIn("Diya Nair", page)
        self.assertIn("24 / 24", page)

    def test_student_dashboard_lists_past_attempts(self):
        call = self.login("kabir")
        _, questions = db.get_quiz(3)
        call("/quiz/3", self.answers(questions, right=range(3)))  # 12 of 16 = 75%
        _, _, page = call("/dashboard")
        self.assertIn("Web and HTTP Basics", page)
        self.assertIn("12 / 16", page)
        self.assertTrue(re.search(r">B</span>", page))

    def test_static_files_cannot_escape_the_folder(self):
        call = self.browser()
        self.assertEqual(call("/static/style.css")[0], 200)
        self.assertEqual(call("/static/../db.py")[0], 404)


if __name__ == "__main__":
    unittest.main()
