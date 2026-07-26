from django.db import models
from enrollments.models import Enrollment
from courses.models import Lesson
class LessonProgress(models.Model):
    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.CASCADE,
        related_name="lesson_progression"
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="progression_records"
    )
    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["enrollment", "lesson"],
                name="unique_enrollment_lesson_progress"
            )
        ]
    def __str__(self):
        return f"{self.enrollment.student.username} - {self.lesson.title}"