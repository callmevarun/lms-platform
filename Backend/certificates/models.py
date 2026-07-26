from django.db import models

from enrollments.models import Enrollment


class Certificate(models.Model):

    STATUS_CHOICES = [
        ("VALID", "Valid"),
        ("REVOKED", "Revoked"),
    ]

    enrollment = models.OneToOneField(
        Enrollment,
        on_delete=models.CASCADE,
        related_name="certificate"
    )

    verification_code = models.CharField(
        max_length=50,
        unique=True
    )

    issued_at = models.DateTimeField(
        auto_now_add=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="VALID"
    )

    revoked_reason = models.TextField(
        blank=True
    )

    revoked_at = models.DateTimeField(
        null=True,
        blank=True
    )

    def __str__(self):
        return (
            f"{self.enrollment.student.username} - "
            f"{self.enrollment.course.title}"
        )