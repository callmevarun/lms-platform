from django.urls import path

from . import api_views

urlpatterns = [
    path("courses/", api_views.CourseListView.as_view(), name="course-list"),
    path("courses/<int:course_id>/", api_views.CourseDetailView.as_view(), name="course-detail"),
]