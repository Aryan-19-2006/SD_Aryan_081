"""
MODULE 2: Job Seeker Dashboard — views

Covers:
    - Dashboard overview (stats + recent activity)
    - Resume upload / replace / delete
    - Application tracking list (placeholder-safe until Module 5 lands)
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.apps import apps

from accounts.views import role_required
from accounts.models import User

from .forms import ResumeUploadForm
from .services import get_dashboard_stats, get_recent_applications


@login_required
@role_required(User.Role.JOB_SEEKER)
def dashboard_view(request):
    profile = request.user.jobseeker_profile
    stats = get_dashboard_stats(request.user)
    recent_applications = get_recent_applications(request.user)

    return render(request, "jobseeker/dashboard.html", {
        "profile": profile,
        "stats": stats,
        "recent_applications": recent_applications,
    })


@login_required
@role_required(User.Role.JOB_SEEKER)
def resume_upload_view(request):
    profile = request.user.jobseeker_profile

    if request.method == "POST":
        form = ResumeUploadForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Resume uploaded successfully.")
            return redirect("jobseeker:dashboard")
    else:
        form = ResumeUploadForm(instance=profile)

    return render(request, "jobseeker/resume_upload.html", {
        "form": form,
        "profile": profile,
    })


@login_required
@role_required(User.Role.JOB_SEEKER)
def resume_delete_view(request):
    profile = request.user.jobseeker_profile
    if request.method == "POST" and profile.resume:
        profile.resume.delete(save=False)
        profile.resume = None
        profile.save()
        messages.info(request, "Resume removed.")
    return redirect("jobseeker:dashboard")


@login_required
@role_required(User.Role.JOB_SEEKER)
def applications_view(request):
    """
    Full application tracking list. Reads live data once the `applications`
    app (Module 5) is installed; shows a friendly placeholder until then.
    """
    applications = None
    module_ready = apps.is_installed("applications")

    if module_ready:
        Application = apps.get_model("applications", "Application")
        applications = (
            Application.objects.filter(applicant=request.user)
            .select_related("job")
            .order_by("-applied_at")
        )

    return render(request, "jobseeker/applications.html", {
        "applications": applications,
        "module_ready": module_ready,
    })
