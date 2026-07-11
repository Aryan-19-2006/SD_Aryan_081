"""
MODULE 5: Application Management — views

Covers:
    - Job Seeker: apply for a job, withdraw an application
    - Recruiter: view applicants for a job, change application status
    (Full stats dashboards for either role are Module 2 / Module 6 — this
    file only owns the application lifecycle itself.)
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404

from accounts.models import User
from accounts.views import role_required
from jobs.models import Job

from .models import Application
from .forms import ApplyForm, ApplicationStatusForm


# ---------------------------------------------------------------------------
# Job Seeker actions
# ---------------------------------------------------------------------------
@login_required
@role_required(User.Role.JOB_SEEKER)
def apply_view(request, job_id):
    job = get_object_or_404(Job, pk=job_id)

    if not job.is_live:
        messages.error(request, "This job is no longer accepting applications.")
        return redirect("jobs:job_detail", pk=job.pk)

    existing = Application.objects.filter(job=job, applicant=request.user).exclude(
        status=Application.Status.WITHDRAWN
    ).first()
    if existing:
        messages.info(request, "You've already applied to this job.")
        return redirect("jobs:job_detail", pk=job.pk)

    if request.method == "POST":
        form = ApplyForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.applicant = request.user
            try:
                application.save()
            except IntegrityError:
                messages.info(request, "You've already applied to this job.")
                return redirect("jobs:job_detail", pk=job.pk)
            messages.success(request, f'Application submitted for "{job.title}"!')
            return redirect("jobseeker:applications")
    else:
        form = ApplyForm()

    return render(request, "applications/apply_form.html", {"form": form, "job": job})


@login_required
@role_required(User.Role.JOB_SEEKER)
def withdraw_view(request, pk):
    application = get_object_or_404(Application, pk=pk)
    if application.applicant_id != request.user.id:
        return HttpResponseForbidden("You don't have permission to modify this application.")

    if application.is_terminal:
        messages.error(request, "This application can no longer be withdrawn.")
        return redirect("jobseeker:applications")

    if request.method == "POST":
        application.status = Application.Status.WITHDRAWN
        application.save(update_fields=["status", "updated_at"])
        messages.info(request, f'Withdrawn your application for "{application.job.title}".')
        return redirect("jobseeker:applications")

    return render(request, "applications/withdraw_confirm.html", {"application": application})


# ---------------------------------------------------------------------------
# Recruiter actions
# ---------------------------------------------------------------------------
@login_required
@role_required(User.Role.RECRUITER)
def job_applicants_view(request, job_id):
    job = get_object_or_404(Job, pk=job_id)
    if job.recruiter_id != request.user.id:
        return HttpResponseForbidden("You don't have permission to view these applicants.")

    applicants = (
        Application.objects.filter(job=job)
        .exclude(status=Application.Status.WITHDRAWN)
        .select_related("applicant__jobseeker_profile")
    )

    return render(request, "applications/job_applicants.html", {
        "job": job,
        "applicants": applicants,
    })


@login_required
@role_required(User.Role.RECRUITER)
def update_status_view(request, pk):
    application = get_object_or_404(Application, pk=pk)
    if application.job.recruiter_id != request.user.id:
        return HttpResponseForbidden("You don't have permission to modify this application.")

    if request.method == "POST":
        form = ApplicationStatusForm(request.POST, instance=application)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                f"{application.applicant.get_full_name() or application.applicant.email}'s "
                f"status updated to {application.get_status_display()}.",
            )
    return redirect("applications:job_applicants", job_id=application.job_id)
