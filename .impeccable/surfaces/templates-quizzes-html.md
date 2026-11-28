---
version: 1
slug: "templates-quizzes-html"
primary_target: "templates/quizzes.html"
related_targets: ["templates/login.html","templates/quiz.html","templates/result.html","templates/student_dashboard.html","templates/teacher_dashboard.html","templates/snippets.html","templates/base.html","static/style.css"]
---

Scope: Online Quiz Portal web UI (login, quiz list, quiz attempt, result, student dashboard, teacher dashboard, error pages). Visitor mode: Operate.
Audience and job: MCA students attempt short MCQ quizzes once and read their score and grade; one teacher reads every student's score per quiz; an examiner verifies each exam rule in a live demo.
Constraints: Python standard library only; HTML templates separate from Python; no JavaScript; legible on a classroom projector.
Unresolved: none.

## Direction contract
THESIS: The portal is an OMR answer sheet that marks itself: every choice is a lettered bubble filled in ink, every result comes back as a marked sheet with its working shown. It refuses the category default of blue-button LMS cards.
OWN-WORLD: White sheets on a cool grey-blue ground; blue-black ballpoint ink (#172033) for the header, primary buttons and filled bubbles; OMR vermilion (#c2410c) printed furniture only: bubble rings and letters, question numbers, sheet-panel headings and dashed row rules; grade colours only where they carry meaning (A green, B blue, C amber, Fail red); system sans with tabular numerals.
STORY: A student sees what each quiz is worth, fills bubbles, submits once, and reads a marked sheet: count times marks, the sum, the floor at 0, the percentage and the grade. A teacher reads the class score sheet. The examiner can check every rule without asking.
FIRST VIEWPORT: Logged out: login sheet (title, username, password, ink Log in button) beside a vermilion-ruled Demo accounts sheet. Logged in: ink header (brand, Quizzes/Dashboard menu, name, role, Log out); "Quizzes" heading and one-line intro; a white table of Quiz title, Number of questions, Total marks and Status (filled-bubble "Attempted" mark with View result, or the ink "Start quiz" button, the primary action) beside a vermilion-ruled Marking scheme sheet with marks and grade bands.
FORM: OMR Answer Sheet, rank 1 of 7 on the grounded list (Impeccable's pick card, chosen by the user; the roll assigned rank 4, Green Board). seed:0d796b772c73c015
SIGNATURE: answer options are lettered OMR bubbles that fill with ink in 120 ms when chosen; prefers-reduced-motion fills instantly.
FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
