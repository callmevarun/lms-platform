"""
Business logic for quizzes: submitting attempts, scoring, and checking
certificate eligibility.

Why a services.py instead of putting this on the model or in the view?
- Model methods are fine for logic that only touches that model's own fields.
- Scoring an attempt has to read Question/Choice/QuizAnswer and write back
  to QuizAttempt — that's cross-model orchestration, which bloats a model
  class if you put it there ("fat model" done wrong).
- Putting it in the view ties it to HTTP. This same logic will be reused by
  the DRF API later, so keeping it framework-agnostic here means the view
  and the API endpoint both just call submit_attempt().
"""

from django.utils import timezone
from django.db.models import Max


def submit_attempt(attempt):
    """
    Score a QuizAttempt based on its QuizAnswers, freeze the result,
    and mark it submitted. Call this once the student finishes the quiz.
    """
    total_questions = attempt.quiz.questions.count()
    if total_questions == 0:
        raise ValueError("Cannot submit an attempt for a quiz with no questions.")

    correct_count = attempt.answers.filter(selected_choice__is_correct=True).count()
    score = (correct_count / total_questions) * 100

    attempt.score = round(score, 2)
    attempt.is_passed = score >= attempt.quiz.passing_score
    attempt.submitted_at = timezone.now()
    attempt.save()
    return attempt


def get_best_score(enrollment, quiz):
    """
    Best score across all submitted attempts for this enrollment+quiz.
    Computed on read rather than cached — see design notes.
    Returns None if there are no submitted attempts yet.
    """
    result = quiz.attempts.filter(
        enrollment=enrollment,
        submitted_at__isnull=False
    ).aggregate(best=Max("score"))
    return result["best"]


def has_passed(enrollment, quiz):
    best = get_best_score(enrollment, quiz)
    if best is None:
        return False
    return best >= quiz.passing_score


def is_eligible_for_certificate(enrollment):
    """
    Checks every quiz on the enrollment's course that is flagged
    is_required_for_certificate, and confirms the student has passed
    each one. A course with no required quizzes is always eligible
    (quiz-gating is opt-in per quiz).
    """
    required_quizzes = enrollment.course.quizzes.filter(
        is_required_for_certificate=True
    )
    return all(has_passed(enrollment, quiz) for quiz in required_quizzes)
