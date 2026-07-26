from rest_framework import serializers

from courses.serializers import CourseListSerializer
from .models import Enrollment


class EnrollmentSerializer(serializers.ModelSerializer):
    # Nests the course's public-facing fields alongside the enrollment,
    # so a frontend rendering "My Courses" doesn't need a second request
    # per enrollment just to show the course title/price/duration.
    course_detail = CourseListSerializer(source="course", read_only=True)

    class Meta:
        model = Enrollment
        fields = ["id", "course", "course_detail", "enrolled_at", "is_active"]
        read_only_fields = ["enrolled_at", "is_active"]