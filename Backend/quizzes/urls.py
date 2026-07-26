from django.urls import path

from . import api_views

urlpatterns = [
    path("quizzes/<int:quiz_id>/", api_views.QuizDetailView.as_view(), name="quiz-detail"),
    path("quizzes/<int:quiz_id>/attempts/", api_views.StartAttemptView.as_view(), name="quiz-start-attempt"),
    path("attempts/<int:attempt_id>/answers/", api_views.SubmitAnswerView.as_view(), name="attempt-submit-answer"),
    path("attempts/<int:attempt_id>/submit/", api_views.FinalizeAttemptView.as_view(), name="attempt-finalize"),
]
