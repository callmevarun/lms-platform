from rest_framework import permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Course
from .serializers import CourseListSerializer, CourseDetailSerializer


class CourseListView(APIView):
    """
    GET /api/courses/ -- the public catalog.
    AllowAny is set explicitly, even though it matches DRF's own
    default, so the intent (this is meant to be public) is visible
    in the code rather than relying on an unstated global default
    that a future settings change could quietly flip.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        courses = Course.objects.all().select_related("instructor")
        return Response(CourseListSerializer(courses, many=True).data)


class CourseDetailView(APIView):
    """GET /api/courses/<course_id>/ -- full detail with syllabus,
    so a prospective student can see what's inside before enrolling."""
    permission_classes = [permissions.AllowAny]

    def get(self, request, course_id):
        course = get_object_or_404(
            Course.objects.select_related("instructor")
                          .prefetch_related("sections__lessons"),
            id=course_id,
        )
        return Response(CourseDetailSerializer(course).data)