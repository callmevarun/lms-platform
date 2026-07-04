from django.conf import settings
from django.db import models
class Course(models.Model):
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="courses"
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )
    duration_hours = models.PositiveIntegerField()
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    def __str__(self):
        return self.title

class Section(models.Model):
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="sections"
    )
    title = models.CharField(max_length=255)
    description = models.TextField(
        blank=True
    )
    order = models.PositiveIntegerField()
    def __str__(self):
        return self.title

class Lesson(models.Model):
    section = models.ForeignKey(
        Section,
        on_delete=models.CASCADE,
        related_name="lessons"
    )
    title = models.CharField(max_length=255)
    description = models.TextField(
        blank=True
    )
    order = models.PositiveIntegerField()
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    def __str__(self):
        return self.title