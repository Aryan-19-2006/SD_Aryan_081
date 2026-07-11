"""
MODULE 3: Job Management — models

Table created here:
    - Job

Design notes:
    - `category` and `job_type` are stored now (even though full search/filter
      UI is Module 4) so postings are filter-ready from day one.
    - Company info (name, logo, website) is intentionally NOT duplicated onto
      Job — it's read live from `recruiter.recruiter_profile` so editing your
      company profile updates every job listing at once.
    - `is_active` is a manual recruiter toggle (close a job early). Expiry is
      a separate, date-based concept — `is_live` combines both.
"""

from django.conf import settings
from django.db import models
from django.utils import timezone


class Job(models.Model):
    class JobType(models.TextChoices):
        FULL_TIME = "FULL_TIME", "Full Time"
        PART_TIME = "PART_TIME", "Part Time"
        INTERNSHIP = "INTERNSHIP", "Internship"
        REMOTE = "REMOTE", "Remote"

    class Category(models.TextChoices):
        SOFTWARE = "SOFTWARE", "Software Development"
        DATA = "DATA", "Data & Analytics"
        DESIGN = "DESIGN", "Design"
        MARKETING = "MARKETING", "Marketing"
        SALES = "SALES", "Sales"
        OPERATIONS = "OPERATIONS", "Operations"
        HR = "HR", "Human Resources"
        FINANCE = "FINANCE", "Finance"
        OTHER = "OTHER", "Other"

    recruiter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="posted_jobs",
        limit_choices_to={"role": "RECRUITER"},
    )

    title = models.CharField(max_length=150)
    description = models.TextField()
    requirements = models.TextField(
        help_text="One requirement per line, or comma-separated skills."
    )

    location = models.CharField(max_length=100)
    job_type = models.CharField(max_length=20, choices=JobType.choices, default=JobType.FULL_TIME)
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.OTHER)

    salary_min = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    salary_max = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    salary_currency = models.CharField(max_length=10, default="INR")

    vacancies = models.PositiveIntegerField(default=1)
    expiration_date = models.DateField(help_text="Job listing closes automatically after this date.")
    is_active = models.BooleanField(default=True, help_text="Manually close this listing early.")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "job"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["job_type"]),
            models.Index(fields=["category"]),
            models.Index(fields=["location"]),
            models.Index(fields=["expiration_date"]),
        ]

    def __str__(self):
        return f"{self.title} @ {self.company_name}"

    # -- convenience accessors --------------------------------------------
    @property
    def company_name(self):
        return getattr(self.recruiter, "recruiter_profile", None) and self.recruiter.recruiter_profile.company_name or "—"

    @property
    def company_logo(self):
        profile = getattr(self.recruiter, "recruiter_profile", None)
        return profile.company_logo if profile and profile.company_logo else None

    @property
    def is_expired(self):
        return self.expiration_date < timezone.localdate()

        

    @property
    def is_live(self):
        """A job is publicly visible/applicable only if active AND not expired."""
        return self.is_active and not self.is_expired

    @property
    def salary_display(self):
        if not self.salary_min and not self.salary_max:
            return "Not disclosed"
        if self.salary_min and self.salary_max:
            return f"{self.salary_currency} {self.salary_min:,.0f} – {self.salary_max:,.0f}"
        value = self.salary_min or self.salary_max
        return f"{self.salary_currency} {value:,.0f}"

    @property
    def requirements_list(self):
        # Supports either newline- or comma-separated input
        raw = self.requirements.replace(",", "\n")
        return [line.strip() for line in raw.splitlines() if line.strip()]
