"""
MODULE 8: Company Reviews — models

Table created here:
    - CompanyReview

Design notes:
    - A "company" is a Recruiter user (companies don't have their own login
      account in this schema — they're represented by the recruiter who
      manages them). `recruiter` here is that FK.
    - One review per (recruiter, reviewer) pair — re-submitting is an edit,
      not a new row, enforced by unique_together + get_or_create in the view.
"""

from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class CompanyReview(models.Model):
    recruiter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="company_reviews",
        limit_choices_to={"role": "RECRUITER"},
        help_text="The recruiter/company being reviewed.",
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="written_reviews",
        limit_choices_to={"role": "JOB_SEEKER"},
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    review_text = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "company_review"
        ordering = ["-created_at"]
        unique_together = [["recruiter", "reviewer"]]
        indexes = [models.Index(fields=["recruiter"])]

    def __str__(self):
        return f"{self.reviewer.email} rated {self.recruiter.recruiter_profile.company_name} {self.rating}★"

    @property
    def stars_range(self):
        """Convenience for templates: [1,1,1,0,0] style filled/empty stars."""
        return [i < self.rating for i in range(5)]
