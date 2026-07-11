"""
MODULE 10: Resume Analyzer — models
MODULE 18: Resume Builder — models (see bottom of file)

Tables created here:
    - ResumeData (Module 10)
    - ResumeTemplate, Project, ResumeBuilderProfile (Module 18)

Also used by:
    - Module 12 (Resume Match Score) reads `extracted_skills` / `raw_text`
"""

from django.conf import settings
from django.db import models


class ResumeData(models.Model):
    """
    One row per job seeker — re-analyzing overwrites the previous extraction
    (a resume replaces its prior analysis, it doesn't accumulate history).
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="resume_data",
        limit_choices_to={"role": "JOB_SEEKER"},
    )

    extracted_name = models.CharField(max_length=150, blank=True)
    extracted_email = models.EmailField(blank=True)
    extracted_phone = models.CharField(max_length=30, blank=True)
    extracted_skills = models.TextField(blank=True, help_text="Comma-separated skills detected in the resume.")
    extracted_education = models.TextField(blank=True)
    extracted_experience = models.TextField(blank=True)
    experience_years_guess = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)

    raw_text = models.TextField(blank=True, help_text="Full extracted resume text, used by Module 12's match score.")

    analyzed_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "resume_data"

    def __str__(self):
        return f"ResumeData<{self.user.email}>"

    @property
    def skills_list(self):
        return [s.strip() for s in self.extracted_skills.split(",") if s.strip()]


# =============================================================================
# MODULE 18: Resume Builder — models
#
# Deliberately does NOT duplicate skills/education/experience — those are
# pulled live from JobSeekerProfile (Module 1/2) at PDF-generation time, so
# there's one source of truth. This app only stores what's unique to the
# builder: a summary/objective, project entries, and a template choice.
# =============================================================================

class ResumeTemplate(models.Model):
    """A PDF layout style the job seeker can pick from."""

    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(unique=True, help_text="Used internally to select the PDF layout function.")
    description = models.CharField(max_length=200, blank=True)

    class Meta:
        db_table = "resume_template"

    def __str__(self):
        return self.name


class Project(models.Model):
    """A project entry for the resume builder (spec: 'Create Resume Using: ... Projects')."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="resume_projects",
        limit_choices_to={"role": "JOB_SEEKER"},
    )
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    tech_stack = models.CharField(max_length=255, blank=True, help_text="Comma-separated, e.g. Django, React, PostgreSQL")
    link = models.URLField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "resume_project"
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.title} ({self.user.email})"

    @property
    def tech_list(self):
        return [t.strip() for t in self.tech_stack.split(",") if t.strip()]


class ResumeBuilderProfile(models.Model):
    """
    One row per job seeker holding builder-specific fields (summary, chosen
    template). Everything else the PDF needs (name/email/phone, skills,
    education, experience) is read from User/JobSeekerProfile/Project at
    generation time.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="resume_builder_profile",
        limit_choices_to={"role": "JOB_SEEKER"},
    )
    summary = models.TextField(blank=True, help_text="A short professional summary / objective statement.")
    template = models.ForeignKey(ResumeTemplate, on_delete=models.SET_NULL, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "resume_builder_profile"

    def __str__(self):
        return f"ResumeBuilderProfile<{self.user.email}>"
