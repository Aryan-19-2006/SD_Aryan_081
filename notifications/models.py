"""
MODULE 16: Job Alerts & Notifications — models

Tables created here:
    - Notification
    - JobAlert

Design notes:
    - `Notification` rows are created by signal handlers in signals.py, not
      by the views of other modules — Jobs/Applications/Interviews stay
      completely unaware that notifications exist, keeping this module a
      clean bolt-on rather than requiring edits scattered across the app.
"""

from django.conf import settings
from django.db import models

from jobs.models import Job


class Notification(models.Model):
    class Type(models.TextChoices):
        NEW_JOB = "NEW_JOB", "New Job Alert"
        APPLICATION_STATUS = "APPLICATION_STATUS", "Application Status"
        INTERVIEW = "INTERVIEW", "Interview"
        GENERAL = "GENERAL", "General"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    notification_type = models.CharField(max_length=20, choices=Type.choices, default=Type.GENERAL)
    title = models.CharField(max_length=200)
    message = models.TextField(blank=True)
    link = models.CharField(max_length=255, blank=True, help_text="Relative URL to the relevant page.")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notification"
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "is_read"])]

    def __str__(self):
        return f"{self.title} → {self.user.email}"


class JobAlert(models.Model):
    """A saved search a job seeker wants to be emailed/notified about."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="job_alerts",
        limit_choices_to={"role": "JOB_SEEKER"},
    )
    keyword = models.CharField(max_length=100, blank=True, help_text="Matches job title or description.")
    category = models.CharField(max_length=20, choices=Job.Category.choices, blank=True)
    location = models.CharField(max_length=100, blank=True)
    job_type = models.CharField(max_length=20, choices=Job.JobType.choices, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "job_alert"
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["is_active"])]

    def __str__(self):
        parts = [p for p in [self.keyword, self.get_category_display() if self.category else "", self.location] if p]
        return f"Alert({', '.join(parts) or 'any job'}) for {self.user.email}"

    def matches(self, job: Job) -> bool:
        if self.keyword and self.keyword.lower() not in f"{job.title} {job.description}".lower():
            return False
        if self.category and self.category != job.category:
            return False
        if self.location and self.location.lower() not in job.location.lower():
            return False
        if self.job_type and self.job_type != job.job_type:
            return False
        return True
