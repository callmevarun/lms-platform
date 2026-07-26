from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from courses.models import Course
from .models import Enrollment
from .serializers import EnrollmentSerializer


class EnrollCourseView(APIView):
    """
    POST /api/courses/<course_id>/enroll/

    Free courses (price == 0): self-serve, immediate. Uses
    get_or_create rather than create, which makes this endpoint
    idempotent -- a student clicking "Enroll" twice on a course they're
    already in gets back their existing enrollment (200), instead of
    the frontend having to first check "am I already enrolled?" before
    ever calling this endpoint, or this erroring on the unique
    (student, course) constraint.

    Paid courses (price > 0): blocked with 402 Payment Required. That's
    a real, specific HTTP status for exactly this situation -- using it
    now means a frontend can already be built against a stable contract
    ("this course needs payment") well before a payment flow exists,
    rather than the whole enroll action just being silently missing.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, course_id):
        course = get_object_or_404(Course, id=course_id)

        if course.price > 0:
            return Response(
                {"detail": "This is a paid course. Payment is not yet supported."},
                status=status.HTTP_402_PAYMENT_REQUIRED,
            )

        enrollment, created = Enrollment.objects.get_or_create(
            student=request.user, course=course
        )
        return Response(
            EnrollmentSerializer(enrollment).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class MyEnrollmentsView(APIView):
    """GET /api/enrollments/my/ -- the logged-in student's own enrollments."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        enrollments = Enrollment.objects.filter(
            student=request.user
        ).select_related("course")
        return Response(EnrollmentSerializer(enrollments, many=True).data)