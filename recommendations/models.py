"""
MODULE 11: Job Recommendation System — models

Table created here:
    - Recommendation

Design notes:
    - Recommendations are recomputed and re-persisted each time the job
      seeker visits (or clicks "Refresh") — this table is a materialized
      cache of the last computation, not a growing history.
"""

from django.conf import settings
from django.db import models


class Recommendation(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="job_recommendations",
        limit_choices_to={"role": "JOB_SEEKER"},
    )
    job = models.ForeignKey(
        "jobs.Job", on_delete=models.CASCADE, related_name="recommended_to"
    )
    score = models.DecimalField(max_digits=5, decimal_places=1, help_text="0-100 recommendation match score.")
    generated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "recommendation"
        ordering = ["-score"]
        unique_together = [["user", "job"]]
        indexes = [models.Index(fields=["user", "-score"])]

    def __str__(self):
        return f"{self.job.title} → {self.user.email} ({self.score}%)"
