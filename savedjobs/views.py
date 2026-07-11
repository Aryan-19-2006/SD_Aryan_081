"""
MODULE 7: Saved Jobs — views

Covers:
    - Toggle bookmark (save/unsave) on a job — called from job detail/list
    - Saved jobs list
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseRedirect
from django.urls import reverse

from accounts.models import User
from accounts.views import role_required
from jobs.models import Job

from .models import SavedJob


@login_required
@role_required(User.Role.JOB_SEEKER)
def toggle_save_view(request, job_id):
    job = get_object_or_404(Job, pk=job_id)
    saved, created = SavedJob.objects.get_or_create(user=request.user, job=job)

    if not created:
        saved.delete()
        messages.info(request, f'Removed "{job.title}" from saved jobs.')
    else:
        messages.success(request, f'Saved "{job.title}".')

    # Return the visitor to wherever they clicked the bookmark from
    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER") or reverse("jobs:job_detail", args=[job.pk])
    return HttpResponseRedirect(next_url)


@login_required
@role_required(User.Role.JOB_SEEKER)
def saved_jobs_list_view(request):
    saved = (
        SavedJob.objects.filter(user=request.user)
        .select_related("job__recruiter__recruiter_profile")
    )
    return render(request, "savedjobs/saved_jobs_list.html", {"saved": saved})
