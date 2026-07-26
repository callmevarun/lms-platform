from django.db import models
from enrollments.models import Enrollment
from django.core.validators import (
    MinValueValidator,
    MaxValueValidator
)
from courses.models import Lesson
class CourseReview(models.Model):
   enrollment=models.OneToOneField(
      Enrollment,
      on_delete=models.CASCADE,
      related_name="course_review"
   ) 
   rating = models.DecimalField(
    max_digits=2,
    decimal_places=1,
    validators=[
        MinValueValidator(0),
        MaxValueValidator(5)
    ]
)
   comment=models.TextField(
      blank=False
   )
   created_at=models.DateTimeField(auto_now_add=True)
   updated_at=models.DateTimeField(auto_now=True)
   def __str__(self):
      return f"{self.enrollment.student.username} - " f"{self.enrollment.course.title}"
class LessonFeedback(models.Model):
    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.CASCADE,
        related_name="lesson_feedbacks"
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="feedbacks"
    )
    rating = models.DecimalField(
        max_digits=2,
        decimal_places=1,
        validators=[
         MinValueValidator(0),
         MaxValueValidator(5)
      ]
    )
    comment = models.TextField(
        blank=True
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["enrollment", "lesson"],
                name="unique_enrollment_lesson_feedback"
            )
        ]
    def __str__(self):
        return (
            f"{self.enrollment.student.username} - "
            f"{self.lesson.title}"
        )