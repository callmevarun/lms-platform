from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404

from enrollments.models import Enrollment
from .models import Quiz, QuizAttempt, QuizAnswer
from .serializers import (
    QuizTakeSerializer, QuizAttemptSerializer, QuizAnswerSerializer,
    QuizAttemptResultSerializer,
)
from .services import submit_attempt


def _get_enrollment_or_403(user, course):
    """
    Shared ownership check: a student may only interact with a quiz if
    they are enrolled in the course it belongs to. Written once here so
    every view below enforces it the same way, instead of repeating a
    slightly-different filter() in each view (a common source of bugs --
    two views that are SUPPOSED to enforce the same rule quietly drifting
    apart after edits).
    """
    enrollment = Enrollment.objects.filter(student=user, course=course).first()
    if enrollment is None:
        raise PermissionDenied("You are not enrolled in the course this quiz belongs to.")
    return enrollment


class QuizDetailView(APIView):
    """GET /api/quizzes/<quiz_id>/ -- fetch a quiz to take it.
    Uses QuizTakeSerializer, which never includes is_correct."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, quiz_id):
        quiz = get_object_or_404(Quiz, id=quiz_id)
        _get_enrollment_or_403(request.user, quiz.course)
        return Response(QuizTakeSerializer(quiz).data)


class StartAttemptView(APIView):
    """
    GET  /api/quizzes/<quiz_id>/attempts/ -- list this student's own
         past attempts for this quiz, most recent first.
    POST /api/quizzes/<quiz_id>/attempts/ -- begin a new attempt.
         Always creates a NEW QuizAttempt (never reuses an old one),
         since the "unlimited attempts, best score wins" design means
         every attempt is its own independent record -- see
         quizzes.services.get_best_score.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, quiz_id):
        quiz = get_object_or_404(Quiz, id=quiz_id)
        enrollment = _get_enrollment_or_403(request.user, quiz.course)
        attempts = QuizAttempt.objects.filter(
            enrollment=enrollment, quiz=quiz
        ).order_by("-started_at")
        return Response(QuizAttemptSerializer(attempts, many=True).data)

    def post(self, request, quiz_id):
        quiz = get_object_or_404(Quiz, id=quiz_id)
        enrollment = _get_enrollment_or_403(request.user, quiz.course)
        attempt = QuizAttempt.objects.create(enrollment=enrollment, quiz=quiz)
        return Response(QuizAttemptSerializer(attempt).data, status=status.HTTP_201_CREATED)


class SubmitAnswerView(APIView):
    """POST /api/attempts/<attempt_id>/answers/ -- record/update the
    student's choice for one question, body: {"question": id, "selected_choice": id}.

    Uses update_or_create rather than create, because a student changing
    their mind on a question before final submission should overwrite
    their previous answer for that question, not collide with the
    unique(attempt, question) constraint on QuizAnswer."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, attempt_id):
        attempt = get_object_or_404(QuizAttempt, id=attempt_id)

        if attempt.enrollment.student_id != request.user.id:
            raise PermissionDenied("This attempt does not belong to you.")
        if attempt.submitted_at is not None:
            raise ValidationError("This attempt has already been submitted; answers are locked.")

        question_id = request.data.get("question")
        choice_id = request.data.get("selected_choice")
        if not question_id or not choice_id:
            raise ValidationError("Both 'question' and 'selected_choice' are required.")

        answer, _ = QuizAnswer.objects.update_or_create(
            attempt=attempt,
            question_id=question_id,
            defaults={"selected_choice_id": choice_id},
        )
        return Response(QuizAnswerSerializer(answer).data, status=status.HTTP_200_OK)


class FinalizeAttemptView(APIView):
    """POST /api/attempts/<attempt_id>/submit/ -- lock the attempt and
    score it via the existing submit_attempt() service. No scoring logic
    lives here -- this view's only job is enforcing who is allowed to
    call submit_attempt() and when."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, attempt_id):
        attempt = get_object_or_404(QuizAttempt, id=attempt_id)

        if attempt.enrollment.student_id != request.user.id:
            raise PermissionDenied("This attempt does not belong to you.")
        if attempt.submitted_at is not None:
            raise ValidationError("This attempt has already been submitted.")

        # Every question must have an answer before this attempt can be
        # scored. Using set difference (not a count comparison) so the
        # error message can tell the student exactly which question IDs
        # are still unanswered, not just "1 is missing".
        answered_question_ids = set(attempt.answers.values_list("question_id", flat=True))
        all_question_ids = set(attempt.quiz.questions.values_list("id", flat=True))
        missing = all_question_ids - answered_question_ids
        if missing:
            raise ValidationError(
                f"All questions must be answered before submitting. "
                f"Missing question IDs: {sorted(missing)}"
            )

        try:
            submit_attempt(attempt)
        except ValueError as err:
            # Raised by submit_attempt if the quiz has zero questions.
            raise ValidationError(str(err))

        # QuizAttemptResultSerializer (not the plain QuizAttemptSerializer)
        # because the attempt is now locked and scored -- this is the one
        # place is_correct is safe to expose, per-question.
        return Response(QuizAttemptResultSerializer(attempt).data)