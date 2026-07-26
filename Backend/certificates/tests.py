from django.test import TestCase
from django.contrib.auth import get_user_model

from courses.models import Course
from enrollments.models import Enrollment
from quizzes.models import Quiz, Question, Choice, QuizAttempt, QuizAnswer
from quizzes.services import submit_attempt, is_eligible_for_certificate
from certificates.services import issue_certificate, NotEligibleError

User = get_user_model()


class CertificateIssuanceFlowTests(TestCase):
    """
    Integration tests covering the full path: enrollment -> quiz attempts
    -> certificate issuance.

    Why TestCase instead of manual shell testing: Django wraps every test
    method in its own DB transaction and rolls it back afterward. Each
    test method below starts from a guaranteed-clean database, with no
    leftover rows from a previous run and no stale in-memory objects
    carried over between methods -- exactly the two problems that kept
    tripping us up in the shell. Run this once, get the same result
    every time, on any machine, forever.
    """

    def setUp(self):
        # Runs fresh before EVERY test method below -- this is what
        # replaces re-typing student/course/enrollment by hand each time.
        self.student = User.objects.create_user(
            username="teststudent", password="testpass123"
        )
        self.course = Course.objects.create(
            title="Test Course",
            description="A course for testing the quiz/certificate flow",
            duration_hours=10,
            instructor=self.student,
        )
        self.enrollment = Enrollment.objects.create(
            student=self.student, course=self.course
        )

    def _create_quiz_with_one_question(self, passing_score=50, required=True):
        """Shared setup for tests that need a gating quiz. Not a test
        itself -- the leading underscore signals that to Django's test
        runner and to anyone reading this file."""
        quiz = Quiz.objects.create(
            course=self.course,
            title="Final Exam",
            passing_score=passing_score,
            is_required_for_certificate=required,
        )
        question = Question.objects.create(quiz=quiz, text="What is 2 + 2?", order=1)
        correct = Choice.objects.create(question=question, text="4", is_correct=True)
        wrong = Choice.objects.create(question=question, text="5", is_correct=False)
        return quiz, question, correct, wrong

    def test_certificate_issues_when_no_quizzes_required(self):
        """A course with zero required quizzes should always be eligible."""
        cert = issue_certificate(self.enrollment)
        self.assertEqual(cert.status, "VALID")
        self.assertEqual(len(cert.verification_code), 16)

    def test_certificate_blocked_when_required_quiz_not_attempted(self):
        self._create_quiz_with_one_question()
        with self.assertRaises(NotEligibleError):
            issue_certificate(self.enrollment)

    def test_certificate_blocked_when_required_quiz_failed(self):
        quiz, question, correct, wrong = self._create_quiz_with_one_question(passing_score=50)
        attempt = QuizAttempt.objects.create(enrollment=self.enrollment, quiz=quiz)
        QuizAnswer.objects.create(attempt=attempt, question=question, selected_choice=wrong)
        submit_attempt(attempt)

        self.assertEqual(attempt.score, 0.0)
        self.assertFalse(attempt.is_passed)
        with self.assertRaises(NotEligibleError):
            issue_certificate(self.enrollment)

    def test_certificate_issues_after_passing_required_quiz(self):
        quiz, question, correct, wrong = self._create_quiz_with_one_question(passing_score=50)
        attempt = QuizAttempt.objects.create(enrollment=self.enrollment, quiz=quiz)
        QuizAnswer.objects.create(attempt=attempt, question=question, selected_choice=correct)
        submit_attempt(attempt)

        self.assertEqual(attempt.score, 100.0)
        self.assertTrue(attempt.is_passed)
        self.assertTrue(is_eligible_for_certificate(self.enrollment))

        cert = issue_certificate(self.enrollment)
        self.assertEqual(cert.status, "VALID")

    def test_best_score_wins_across_multiple_attempts(self):
        """Unlimited attempts, best score counts: a failed attempt
        followed by a passing one should still unlock the certificate."""
        quiz, question, correct, wrong = self._create_quiz_with_one_question(passing_score=50)

        failed_attempt = QuizAttempt.objects.create(enrollment=self.enrollment, quiz=quiz)
        QuizAnswer.objects.create(attempt=failed_attempt, question=question, selected_choice=wrong)
        submit_attempt(failed_attempt)

        passed_attempt = QuizAttempt.objects.create(enrollment=self.enrollment, quiz=quiz)
        QuizAnswer.objects.create(attempt=passed_attempt, question=question, selected_choice=correct)
        submit_attempt(passed_attempt)

        self.assertTrue(is_eligible_for_certificate(self.enrollment))
        cert = issue_certificate(self.enrollment)
        self.assertEqual(cert.status, "VALID")

    def test_cannot_issue_duplicate_certificate(self):
        issue_certificate(self.enrollment)
        with self.assertRaises(ValueError):
            issue_certificate(self.enrollment)
