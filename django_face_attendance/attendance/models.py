from django.db import models
from django.utils import timezone


class Person(models.Model):
    """Model to store registered persons with their face encoding."""
    full_name = models.CharField(max_length=100)
    face_encoding = models.BinaryField()  # Store face encoding as binary data
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Person'
        verbose_name_plural = 'Persons'
        ordering = ['-registered_at']

    def __str__(self):
        return self.full_name


class AttendanceRecord(models.Model):
    """Model to store attendance records."""
    person = models.ForeignKey(Person, on_delete=models.CASCADE, related_name='attendance_records')
    timestamp = models.DateTimeField(auto_now_add=True)
    date = models.DateField(default=timezone.now)

    class Meta:
        verbose_name = 'Attendance Record'
        verbose_name_plural = 'Attendance Records'
        ordering = ['-timestamp']
        # Ensure one attendance record per person per day
        constraints = [
            models.UniqueConstraint(
                fields=['person', 'date'],
                name='unique_attendance_per_day'
            )
        ]

    def __str__(self):
        return f"{self.person.full_name} - {self.date}"