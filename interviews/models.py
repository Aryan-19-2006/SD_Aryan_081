"""
MODULE 13: Interview Scheduler — models

Table created here:
    - Interview

Design notes:
    - One interview per Application (OneToOne) — re-scheduling updates the
      same row rather than creating history. If a project needs full
      reschedule history later, this can be changed to a FK + "is_current"
      flag without touching other modules (only this app's views/templates
      would need updating).
    - Field name `application` matches what dashboard/services.py (Module 6)
      already expects via the app registry.
"""

from django.db import models


class Interview(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = "SCHEDULED", "Scheduled"
        CONFIRMED = "CONFIRMED", "Confirmed by Candidate"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    application = models.OneToOneField(
        "applications.Application", on_delete=models.CASCADE, related_name="interview"
    )
    scheduled_date = models.DateField()
    scheduled_time = models.TimeField()
    meeting_link = models.URLField(blank=True, help_text="Video call link (Zoom, Meet, Teams, etc.)")
    location = models.CharField(max_length=200, blank=True, help_text="For in-person interviews.")
    notes = models.TextField(blank=True, help_text="Agenda, interviewer name, what to bring, etc.")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "interview"
        ordering = ["scheduled_date", "scheduled_time"]
        indexes = [models.Index(fields=["scheduled_date"]), models.Index(fields=["status"])]

    def __str__(self):
        return f"Interview: {self.application.applicant.email} for {self.application.job.title}"

    @property
    def is_upcoming(self):
        from django.utils import timezone
        if self.status in (self.Status.COMPLETED, self.Status.CANCELLED):
            return False
        today = timezone.localdate()
        now_time = timezone.localtime().time()
        if self.scheduled_date > today:
            return True
        if self.scheduled_date == today:
            return self.scheduled_time >= now_time
        return False
