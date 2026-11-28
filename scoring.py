"""Scoring rules (pure functions, no I/O).

+4 for a correct answer, -1 for a wrong one, 0 for an unanswered question.
The final score never drops below 0.
"""

MARKS_CORRECT = 4
MARKS_WRONG = -1
GRADE_BANDS = ((80, "A"), (60, "B"), (40, "C"))  # minimum percentage -> grade


def score_answers(answer_key, responses):
    """Mark responses against the answer key.

    answer_key: {question_id: correct option}
    responses:  {question_id: chosen option}; missing or "" means unanswered
    """
    correct = wrong = 0
    for question_id, right_option in answer_key.items():
        chosen = responses.get(question_id)
        if not chosen:
            continue
        if chosen == right_option:
            correct += 1
        else:
            wrong += 1
    return {
        "correct": correct,
        "wrong": wrong,
        "unanswered": len(answer_key) - correct - wrong,
        "score": max(0, correct * MARKS_CORRECT + wrong * MARKS_WRONG),
        "total": len(answer_key) * MARKS_CORRECT,
    }


def grade(score, total):
    """Return (percentage rounded to 1 decimal, grade letter)."""
    percent = score * 100 / total
    letter = next((g for minimum, g in GRADE_BANDS if percent >= minimum), "Fail")
    return round(percent, 1), letter
