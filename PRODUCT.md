# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Python standard library only (exam rule: native Python and native libraries): `http.server`, `sqlite3`, `string.Template`, `hashlib`, `secrets`, `http.cookies`. HTML templates live in `templates/`, CSS in `static/`. No third-party packages.

## Users

- **Students** of a training institute: log in, attempt short multiple-choice quizzes (once each), see score, grade and past attempts.
- **Teacher**: logs in to see every student's score for each quiz; cannot attempt quizzes.
- **Examiner**: watches a live demo and reads the code (MCA Semester I end-semester exam, course E1CAB603).

## Product Purpose

Run short quizzes online without manual marking: the app checks answers and calculates score and grade automatically. Success: every requirement in the exam paper works in a live demo with no errors.

## Operating Context

Runs on a laptop at localhost and is demoed to an examiner; screenshots, a screen recording and a presentation of at most 7 slides go to the LMS; source goes to GitHub. Submission files are named RegNo_Name (2611022250051_NiraadSiddharthBhuva).

## Capabilities and Constraints

- Login with username and password; wrong details show an error; 3 failed attempts block that username for 5 minutes; only logged-in users can open other pages; Logout ends the session.
- Quiz list table: Quiz Title, Number of Questions, Total Marks; a quiz the student already attempted shows "Attempted".
- One attempt per student per quiz; a quiz cannot be submitted with every question unanswered.
- Scoring: +4 correct, -1 wrong, 0 unanswered; the score never goes below 0. Grade: A for 80% and above, B 60-79%, C 40-59%, Fail below 40%.
- Student dashboard: all past attempts with score and grade. Teacher dashboard: every student's score for each quiz.
- Code quality: meaningful function names, comments, templates separate from Python logic.

## Evidence on Hand

The exam question paper (SET C). Quiz questions and demo accounts are seed data written for the demo; there is no real student data.

## Product Principles

1. Every rule in the paper is visible in the interface, so the examiner can verify it at a glance.
2. Nothing to install: the standard library is the whole stack.
3. Familiar web controls; no feature should take more than a few seconds to find.
