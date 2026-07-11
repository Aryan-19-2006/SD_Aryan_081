"""
MODULE 6: Recruiter Dashboard — stats aggregation

Jobs (Module 3) and Applications (Module 5) are already installed, so those
counts are queried directly. Interviews Scheduled looks up the `interviews`
app (Module 13) via the app registry — reports 0 gracefully until then,
exactly like jobseeker/services.py does for applications/saved-jobs.
"""

from django.apps import apps
from django.utils import timezone

from jobs.models import Job
from applications.models import Application


def get_recruiter_stats(user):
    jobs_qs = Job.objects.filter(recruiter=user)
    today = timezone.localdate()

    stats = {
        "total_jobs": jobs_qs.count(),
        "active_jobs": jobs_qs.filter(is_active=True, expiration_date__gte=today).count(),
        "total_applicants": Application.objects.filter(job__recruiter=user)
            .exclude(status=Application.Status.WITHDRAWN).count(),
        "interviews_scheduled": 0,
    }

    if apps.is_installed("interviews"):
        Interview = apps.get_model("interviews", "Interview")
        stats["interviews_scheduled"] = Interview.objects.filter(
            application__job__recruiter=user
        ).count()

    return stats


def get_recent_jobs(user, limit=5):
    return Job.objects.filter(recruiter=user).order_by("-created_at")[:limit]


def get_recent_applicants(user, limit=5):
    return (
        Application.objects.filter(job__recruiter=user)
        .exclude(status=Application.Status.WITHDRAWN)
        .select_related("applicant", "job")
        .order_by("-applied_at")[:limit]
    )
