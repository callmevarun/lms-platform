from django.urls import path

from . import api_views

urlpatterns = [
    path("courses/<int:course_id>/enroll/", api_views.EnrollCourseView.as_view(), name="course-enroll"),
    path("enrollments/my/", api_views.MyEnrollmentsView.as_view(), name="my-enrollments"),
]