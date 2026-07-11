"""
MODULE 5: Application Management — models

Table created here:
    - Application

Design notes:
    - `status` choices match Module 2's dashboard stat cards exactly
      (Applied / Shortlisted / Selected / Rejected) plus a WITHDRAWN state
      so history is preserved instead of deleted.
    - A partial-unique constraint prevents duplicate *active* applications
      to the same job, while still allowing a re-apply after withdrawing.
    - Field name `applicant` / `applied_at` intentionally matches what
      jobseeker/services.py already expects (that file was written ahead
      of this model, forward-compatible via the app registry).
"""

from django.conf import settings
from django.db import models


class Application(models.Model):
    class Status(models.TextChoices):
        APPLIED = "APPLIED", "Applied"
        SHORTLISTED = "SHORTLISTED", "Shortlisted"
        SELECTED = "SELECTED", "Selected"
        REJECTED = "REJECTED", "Rejected"
        WITHDRAWN = "WITHDRAWN", "Withdrawn"

    job = models.ForeignKey(
        "jobs.Job", on_delete=models.CASCADE, related_name="applications"
    )
    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="applications",
        limit_choices_to={"role": "JOB_SEEKER"},
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.APPLIED)
    cover_letter = models.TextField(blank=True)

    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "application"
        ordering = ["-applied_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["applicant"]),
            models.Index(fields=["job"]),
        ]
        constraints = [
            # A job seeker can only have ONE active (non-withdrawn) application
            # per job at a time — but can re-apply after withdrawing.
            models.UniqueConstraint(
                fields=["job", "applicant"],
                condition=~models.Q(status="WITHDRAWN"),
                name="unique_active_application_per_job",
            )
        ]

    def __str__(self):
        return f"{self.applicant.email} → {self.job.title} ({self.status})"

    @property
    def is_terminal(self):
        """True once the application can no longer be withdrawn/changed by the seeker."""
        return self.status in (self.Status.SELECTED, self.Status.REJECTED, self.Status.WITHDRAWN)
