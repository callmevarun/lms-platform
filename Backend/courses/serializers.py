from rest_framework import serializers

from .models import Course, Section, Lesson


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ["id", "title", "description", "order"]


class SectionSerializer(serializers.ModelSerializer):
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = Section
        fields = ["id", "title", "description", "order", "lessons"]


class CourseListSerializer(serializers.ModelSerializer):
    """
    Lightweight -- used for the public catalog listing. Deliberately
    excludes nested sections/lessons: fetching every lesson for every
    course on a page the student is just browsing (not enrolled in yet)
    would be wasted query cost. That detail is reserved for
    CourseDetailSerializer, once they've clicked into one course.
    """
    instructor_name = serializers.CharField(source="instructor.username", read_only=True)

    class Meta:
        model = Course
        fields = ["id", "title", "slug", "description", "price", "duration_hours", "instructor_name"]


class CourseDetailSerializer(serializers.ModelSerializer):
    """Full detail, including the syllabus (sections -> lessons), so a
    prospective student can see what's inside before deciding to enroll."""
    instructor_name = serializers.CharField(source="instructor.username", read_only=True)
    sections = SectionSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = [
            "id", "title", "slug", "description", "price",
            "duration_hours", "instructor_name", "sections",
        ]