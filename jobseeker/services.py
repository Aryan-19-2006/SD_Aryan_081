"""
MODULE 2: Job Seeker Dashboard — stats aggregation

Designed so this file never has to be touched again as later modules land:
we look up the Application / SavedJob models by app label at runtime via
Django's app registry. If Module 5 (Applications) or Module 7 (Saved Jobs)
aren't installed yet, we degrade gracefully to zero counts instead of
raising ImportError.
"""

from django.apps import apps


def get_dashboard_stats(user):
    """
    Returns a dict of dashboard overview numbers for a job seeker.
    Safe to call even before Modules 3/5/7 (Jobs/Applications/SavedJobs)
    are wired in — will just report zeros until then.
    """
    stats = {
        "total_applications": 0,
        "shortlisted": 0,
        "selected": 0,
        "rejected": 0,
        "saved_jobs": 0,
    }

    if apps.is_installed("applications"):
        Application = apps.get_model("applications", "Application")
        qs = Application.objects.filter(applicant=user)
        stats["total_applications"] = qs.count()
        stats["shortlisted"] = qs.filter(status="SHORTLISTED").count()
        stats["selected"] = qs.filter(status="SELECTED").count()
        stats["rejected"] = qs.filter(status="REJECTED").count()

    if apps.is_installed("savedjobs"):
        SavedJob = apps.get_model("savedjobs", "SavedJob")
        stats["saved_jobs"] = SavedJob.objects.filter(user=user).count()

    return stats


def get_recent_applications(user, limit=5):
    """Returns the most recent applications for the dashboard's activity feed."""
    if not apps.is_installed("applications"):
        return []
    Application = apps.get_model("applications", "Application")
    return (
        Application.objects.filter(applicant=user)
        .select_related("job")
        .order_by("-applied_at")[:limit]
    )
