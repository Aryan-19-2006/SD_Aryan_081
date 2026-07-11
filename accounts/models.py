"""
MODULE 1: Authentication & User Management — models

Tables created here:
    - User               (custom auth user, email-based login, role field)
    - JobSeekerProfile
    - RecruiterProfile

Design notes:
    - We extend AbstractUser rather than building auth from scratch, so we
      keep Django's battle-tested password hashing, permissions, and admin
      integration for free.
    - `role` decides which profile a user gets. A signal (bottom of file)
      auto-creates the matching profile row the moment a User is created,
      so views never have to worry about a missing profile.
    - Field types (VARCHAR-length CharFields, TEXT, DATE, DECIMAL) are chosen
      to be MySQL-compatible out of the box.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class User(AbstractUser):
    """
    Custom user model. Login is by email (username kept for Django admin
    compatibility but auto-filled from email).
    """

    class Role(models.TextChoices):
        JOB_SEEKER = "JOB_SEEKER", "Job Seeker"
        RECRUITER = "RECRUITER", "Recruiter"
        ADMIN = "ADMIN", "Admin"

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.JOB_SEEKER)
    phone = models.CharField(max_length=15, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        db_table = "user"
        indexes = [models.Index(fields=["email"]), models.Index(fields=["role"])]

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.role})"

    @property
    def is_job_seeker(self):
        return self.role == self.Role.JOB_SEEKER

    @property
    def is_recruiter(self):
        return self.role == self.Role.RECRUITER


class JobSeekerProfile(models.Model):
    """Extended profile data for Job Seeker role. One-to-one with User."""

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="jobseeker_profile"
    )
    location = models.CharField(max_length=100, blank=True)
    skills = models.TextField(
        blank=True, help_text="Comma-separated skills, e.g. Python, Django, SQL"
    )
    education = models.TextField(blank=True)
    experience_years = models.DecimalField(max_digits=4, decimal_places=1, default=0)
    bio = models.TextField(blank=True)
    profile_picture = models.ImageField(
        upload_to="profile_pics/jobseekers/", blank=True, null=True
    )

    # Resume itself is uploaded/managed in Module 2 (JobSeekerProfile keeps
    # a pointer here so it's queryable from day one).
    resume = models.FileField(upload_to="resumes/", blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "job_seeker_profile"

    def __str__(self):
        return f"JobSeekerProfile<{self.user.email}>"

    @property
    def skills_list(self):
        return [s.strip() for s in self.skills.split(",") if s.strip()]


class RecruiterProfile(models.Model):
    """Extended profile data for Recruiter role. One-to-one with User."""

    class VerificationStatus(models.TextChoices):
        PENDING = "PENDING", "Pending"
        VERIFIED = "VERIFIED", "Verified"
        REJECTED = "REJECTED", "Rejected"
        SUSPENDED = "SUSPENDED", "Suspended"  # Module 17: Recruiter Verification

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="recruiter_profile"
    )
    company_name = models.CharField(max_length=150, blank=True)
    company_website = models.URLField(blank=True)
    company_description = models.TextField(blank=True)
    company_logo = models.ImageField(
        upload_to="company_logos/", blank=True, null=True
    )
    designation = models.CharField(max_length=100, blank=True)

    # Mirrors Module 17 (Recruiter Verification) — kept here too so
    # permission checks (e.g. "can this recruiter post a job?") don't need
    # a join into a table that doesn't exist until that module is built.
    verification_status = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "recruiter_profile"

    def __str__(self):
        return f"RecruiterProfile<{self.user.email}, {self.company_name}>"

    @property
    def is_verified(self):
        return self.verification_status == self.VerificationStatus.VERIFIED


@receiver(post_save, sender=User)
def create_role_profile(sender, instance: User, created, **kwargs):
    """Auto-create the matching profile row whenever a User is created."""
    if not created:
        return
    if instance.role == User.Role.JOB_SEEKER:
        JobSeekerProfile.objects.get_or_create(user=instance)
    elif instance.role == User.Role.RECRUITER:
        RecruiterProfile.objects.get_or_create(user=instance)
