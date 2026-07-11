"""
MODULE 7: Saved Jobs — models

Table created here:
    - SavedJob

Design notes:
    - Field name `user` (not `job_seeker`) intentionally matches what
      jobseeker/services.py already expects — that file was written ahead
      of this model, forward-compatible via the app registry, exactly like
      the `applications` app was in Module 5.
    - `unique_together` prevents saving the same job twice; the toggle view
      uses get_or_create/delete instead of raising on the constraint.
"""

from django.conf import settings
from django.db import models


class SavedJob(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="saved_jobs",
        limit_choices_to={"role": "JOB_SEEKER"},
    )
    job = models.ForeignKey(
        "jobs.Job", on_delete=models.CASCADE, related_name="saved_by"
    )
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "saved_job"
        ordering = ["-saved_at"]
        unique_together = [["user", "job"]]
        indexes = [models.Index(fields=["user"])]

    def __str__(self):
        return f"{self.user.email} saved {self.job.title}"
