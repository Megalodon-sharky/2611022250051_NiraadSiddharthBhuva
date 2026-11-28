"""SQLite data layer: schema, demo seed data, password hashing and queries."""
import hashlib
import hmac
import json
import secrets
import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).with_name("quiz.db")
PBKDF2_ROUNDS = 100_000

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id        INTEGER PRIMARY KEY,
    username  TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    role      TEXT NOT NULL CHECK (role IN ('student', 'teacher')),
    salt      TEXT NOT NULL,
    pw_hash   TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS quizzes (
    id    INTEGER PRIMARY KEY,
    title TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS questions (
    id       INTEGER PRIMARY KEY,
    quiz_id  INTEGER NOT NULL REFERENCES quizzes (id),
    text     TEXT NOT NULL,
    option_a TEXT NOT NULL,
    option_b TEXT NOT NULL,
    option_c TEXT NOT NULL,
    option_d TEXT NOT NULL,
    answer   TEXT NOT NULL CHECK (answer IN ('A', 'B', 'C', 'D'))
);
CREATE TABLE IF NOT EXISTS attempts (
    id         INTEGER PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users (id),
    quiz_id    INTEGER NOT NULL REFERENCES quizzes (id),
    correct    INTEGER NOT NULL,
    wrong      INTEGER NOT NULL,
    unanswered INTEGER NOT NULL,
    score      INTEGER NOT NULL,
    total      INTEGER NOT NULL,
    answers    TEXT NOT NULL DEFAULT '{}',  -- chosen options as JSON {"question id": "B"}
    taken_at   TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    UNIQUE (user_id, quiz_id)  -- the database itself allows one attempt per quiz
);
"""

# Demo accounts: (username, password, full name, role)
USERS = [
    ("teacher", "teacher123", "Dr. Ananya Rao", "teacher"),
    ("aarav", "aarav123", "Aarav Sharma", "student"),
    ("diya", "diya123", "Diya Nair", "student"),
    ("kabir", "kabir123", "Kabir Khan", "student"),
]

# Question bank: quiz title -> [(question, [option A, B, C, D], correct letter)]
QUIZZES = {
    "Python Basics": [
        ("What does type(3 / 2) return in Python 3?",
         ["<class 'float'>", "<class 'int'>", "<class 'double'>", "<class 'decimal'>"], "A"),
        ("Which keyword starts a function definition?",
         ["func", "function", "def", "define"], "C"),
        ('What is len("Python")?', ["5", "6", "7", "It raises an error"], "B"),
        ("Which of these types is immutable?", ["list", "dict", "set", "tuple"], "D"),
        ("What is the value of 2 ** 3?", ["6", "9", "8", "5"], "C"),
    ],
    "Data Structures in Python": [
        ("Which list method adds an item to the end of the list?",
         ["add()", "push()", "insert()", "append()"], "D"),
        ('Which expression returns None instead of raising KeyError when "a" is not in dict d?',
         ['d["a"]', 'd.get("a")', 'd.fetch("a")', 'd.find("a")'], "B"),
        ("What is [1, 2, 3][-1]?", ["3", "1", "-1", "IndexError"], "A"),
        ("Which built-in type keeps only unique items?", ["list", "tuple", "set", "str"], "C"),
        ("What does [x * 2 for x in range(3)] produce?",
         ["[2, 4, 6]", "[0, 2, 4]", "[0, 1, 2]", "[1, 2, 3]"], "B"),
        ("Which function returns the number of keys in a dict?",
         ["count()", "size()", "length()", "len()"], "D"),
    ],
    "Web and HTTP Basics": [
        ("Which HTTP method should a form use when it changes data on the server?",
         ["GET", "POST", "HEAD", "TRACE"], "B"),
        ("Which status code means the page was not found?", ["200", "301", "500", "404"], "D"),
        ("Which standard-library module provides a basic HTTP server?",
         ["http.server", "urllib.web", "flask", "webserver"], "A"),
        ("An HttpOnly cookie cannot be...",
         ["sent over plain HTTP", "read by JavaScript", "given an expiry date", "read by the server"], "B"),
    ],
}


def connect():
    """Open a connection whose rows behave like dicts (row["title"])."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def fetch_all(sql, params=()):
    with closing(connect()) as conn:
        return conn.execute(sql, params).fetchall()


def fetch_one(sql, params=()):
    with closing(connect()) as conn:
        return conn.execute(sql, params).fetchone()


def hash_password(password, salt):
    """Salted PBKDF2-SHA256 hash, so plain passwords are never stored."""
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), PBKDF2_ROUNDS)
    return digest.hex()


def check_password(user, password):
    """Constant-time comparison of a typed password with the stored hash."""
    return hmac.compare_digest(hash_password(password, user["salt"]), user["pw_hash"])


def init_db():
    """Create the tables and load the demo accounts and quizzes on first run."""
    with closing(connect()) as conn, conn:
        conn.executescript(SCHEMA)
        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]:
            return  # already seeded
        for username, password, full_name, role in USERS:
            salt = secrets.token_hex(16)
            conn.execute(
                "INSERT INTO users (username, full_name, role, salt, pw_hash) VALUES (?, ?, ?, ?, ?)",
                (username, full_name, role, salt, hash_password(password, salt)))
        for title, questions in QUIZZES.items():
            quiz_id = conn.execute("INSERT INTO quizzes (title) VALUES (?)", (title,)).lastrowid
            conn.executemany(
                "INSERT INTO questions (quiz_id, text, option_a, option_b, option_c, option_d, answer)"
                " VALUES (?, ?, ?, ?, ?, ?, ?)",
                [(quiz_id, text, *options, answer) for text, options, answer in questions])


def get_user(username):
    return fetch_one("SELECT * FROM users WHERE username = ?", (username,))


def list_quizzes(user_id=None):
    """Every quiz with its question count and whether this user attempted it."""
    return fetch_all("""
        SELECT q.id, q.title, COUNT(qs.id) AS questions,
               EXISTS (SELECT 1 FROM attempts a
                       WHERE a.quiz_id = q.id AND a.user_id = ?) AS attempted
        FROM quizzes q JOIN questions qs ON qs.quiz_id = q.id
        GROUP BY q.id ORDER BY q.id""", (user_id,))


def get_quiz(quiz_id):
    """Return (quiz, questions); quiz is None when the id does not exist."""
    quiz = fetch_one("SELECT * FROM quizzes WHERE id = ?", (quiz_id,))
    return quiz, fetch_all("SELECT * FROM questions WHERE quiz_id = ? ORDER BY id", (quiz_id,))


def get_attempt(user_id, quiz_id):
    return fetch_one("""
        SELECT a.*, q.title FROM attempts a JOIN quizzes q ON q.id = a.quiz_id
        WHERE a.user_id = ? AND a.quiz_id = ?""", (user_id, quiz_id))


def save_attempt(user_id, quiz_id, result, answers):
    """Store a marked attempt with the chosen options. A second attempt raises sqlite3.IntegrityError."""
    with closing(connect()) as conn, conn:
        conn.execute("""
            INSERT INTO attempts (user_id, quiz_id, correct, wrong, unanswered, score, total, answers)
            VALUES (:user_id, :quiz_id, :correct, :wrong, :unanswered, :score, :total, :answers)""",
                     {"user_id": user_id, "quiz_id": quiz_id, "answers": json.dumps(answers), **result})


def student_attempts(user_id):
    """A student's past attempts, newest first."""
    return fetch_all("""
        SELECT a.*, q.title FROM attempts a JOIN quizzes q ON q.id = a.quiz_id
        WHERE a.user_id = ? ORDER BY a.taken_at DESC, a.id DESC""", (user_id,))


def score_sheet():
    """Students, quizzes, and {(user_id, quiz_id): attempt} for the teacher dashboard."""
    students = fetch_all(
        "SELECT id, username, full_name FROM users WHERE role = 'student' ORDER BY full_name")
    attempts = {(a["user_id"], a["quiz_id"]): a for a in fetch_all("SELECT * FROM attempts")}
    return students, list_quizzes(), attempts
