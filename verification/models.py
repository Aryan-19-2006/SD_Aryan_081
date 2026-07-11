"""
MODULE 17: Recruiter Verification — models

Table created here:
    - RecruiterVerification

Design notes:
    - `RecruiterProfile.verification_status` (Module 1) remains the current
      source of truth — it's what job posting permission checks read. This
      table is the audit trail: who changed it, when, and why. Two separate
      concerns (current state vs. history) deliberately kept in two tables.
"""

from django.conf import settings
from django.db import models


class RecruiterVerification(models.Model):
    class Action(models.TextChoices):
        VERIFIED = "VERIFIED", "Verified"
        REJECTED = "REJECTED", "Rejected"
        SUSPENDED = "SUSPENDED", "Suspended"
        REINSTATED = "REINSTATED", "Reinstated to Pending"

    recruiter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="verification_logs",
        limit_choices_to={"role": "RECRUITER"},
    )
    action = models.CharField(max_length=20, choices=Action.choices)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="verification_actions_taken",
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "recruiter_verification"
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["recruiter"])]

    def __str__(self):
        return f"{self.recruiter.email} → {self.action} by {self.reviewed_by or 'system'}"
