"""
MODULE 13: Interview Scheduler — views

Covers:
    - Recruiter: schedule/reschedule an interview for an application
    - Job Seeker: view scheduled interviews, confirm attendance
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404

from accounts.models import User
from accounts.views import role_required
from applications.models import Application

from .models import Interview
from .forms import InterviewForm


# ---------------------------------------------------------------------------
# Recruiter
# ---------------------------------------------------------------------------
@login_required
@role_required(User.Role.RECRUITER)
def schedule_interview_view(request, application_id):
    application = get_object_or_404(Application, pk=application_id)
    if application.job.recruiter_id != request.user.id:
        return HttpResponseForbidden("You don't have permission to schedule this interview.")

    instance = getattr(application, "interview", None)

    if request.method == "POST":
        form = InterviewForm(request.POST, instance=instance)
        if form.is_valid():
            interview = form.save(commit=False)
            interview.application = application
            if instance is None:
                interview.status = Interview.Status.SCHEDULED
            interview.save()
            # Move the application forward if it hasn't been already
            if application.status == Application.Status.APPLIED:
                application.status = Application.Status.SHORTLISTED
                application.save(update_fields=["status", "updated_at"])
            messages.success(request, f"Interview scheduled with {application.applicant.get_full_name() or application.applicant.email}.")
            return redirect("applications:job_applicants", job_id=application.job_id)
    else:
        form = InterviewForm(instance=instance)

    return render(request, "interviews/schedule_form.html", {
        "form": form, "application": application, "editing": instance is not None,
    })


# ---------------------------------------------------------------------------
# Job Seeker
# ---------------------------------------------------------------------------
@login_required
@role_required(User.Role.JOB_SEEKER)
def my_interviews_view(request):
    interviews = (
        Interview.objects.filter(application__applicant=request.user)
        .exclude(status=Interview.Status.CANCELLED)
        .select_related("application__job__recruiter__recruiter_profile")
    )
    return render(request, "interviews/my_interviews.html", {"interviews": interviews})


@login_required
@role_required(User.Role.JOB_SEEKER)
def confirm_attendance_view(request, pk):
    interview = get_object_or_404(Interview, pk=pk)
    if interview.application.applicant_id != request.user.id:
        return HttpResponseForbidden("You don't have permission to modify this interview.")

    if request.method == "POST":
        interview.status = Interview.Status.CONFIRMED
        interview.save(update_fields=["status", "updated_at"])
        messages.success(request, "Attendance confirmed!")
    return redirect("interviews:my_interviews")
