from rest_framework import serializers

from .models import Quiz, Question, Choice, QuizAttempt, QuizAnswer


class ChoiceTakeSerializer(serializers.ModelSerializer):
    """
    Used ONLY when a student is viewing a quiz to answer it.
    Deliberately excludes is_correct -- sending that field here would
    hand the answer key to anyone who opens their browser's dev tools.
    Scoring happens exclusively server-side, in quizzes.services.submit_attempt.
    """
    class Meta:
        model = Choice
        fields = ["id", "text"]


class QuestionTakeSerializer(serializers.ModelSerializer):
    choices = ChoiceTakeSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ["id", "text", "order", "choices"]


class QuizTakeSerializer(serializers.ModelSerializer):
    """Full quiz + questions + choices, safe to send to a student
    about to attempt it."""
    questions = QuestionTakeSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = ["id", "title", "passing_score", "questions"]


class QuizAttemptSerializer(serializers.ModelSerializer):
    """Represents an attempt's state -- used both right after creation
    (score/is_passed will be null) and after submission (populated)."""
    class Meta:
        model = QuizAttempt
        fields = ["id", "quiz", "started_at", "submitted_at", "score", "is_passed"]
        read_only_fields = ["started_at", "submitted_at", "score", "is_passed"]


class QuizAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizAnswer
        fields = ["id", "attempt", "question", "selected_choice"]
        read_only_fields = ["attempt"]


class QuizAnswerReviewSerializer(serializers.ModelSerializer):
    """
    Used ONLY after an attempt has been submitted -- this is where
    is_correct is finally safe to expose, since submit_attempt() has
    already run and the attempt is locked. Never reuse this serializer
    for a quiz that's still in progress.
    """
    question_text = serializers.CharField(source="question.text", read_only=True)
    selected_choice_text = serializers.CharField(source="selected_choice.text", read_only=True)
    is_correct = serializers.BooleanField(source="selected_choice.is_correct", read_only=True)
    correct_choice = serializers.SerializerMethodField()

    class Meta:
        model = QuizAnswer
        fields = [
            "question", "question_text",
            "selected_choice", "selected_choice_text",
            "is_correct", "correct_choice",
        ]

    def get_correct_choice(self, obj):
        correct = obj.question.choices.filter(is_correct=True).first()
        if correct is None:
            return None
        return {"id": correct.id, "text": correct.text}


class QuizAttemptResultSerializer(serializers.ModelSerializer):
    """Full result view returned right after FinalizeAttemptView scores
    an attempt: overall score plus a per-question breakdown."""
    answers = QuizAnswerReviewSerializer(many=True, read_only=True)

    class Meta:
        model = QuizAttempt
        fields = ["id", "quiz", "started_at", "submitted_at", "score", "is_passed", "answers"]