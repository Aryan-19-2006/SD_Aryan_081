"""
MODULE 3/4: Job Management + Search & Filter — views

Covers:
    - Public job listing (with Module 4 search & filters) + detail
    - Recruiter: create / update / delete / view-own-jobs
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.apps import apps
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404

from accounts.models import User
from accounts.views import role_required

from .models import Job
from .forms import JobForm, JobFilterForm

try:
    from resumeai.services import compute_match_score
except ImportError:
    compute_match_score = None


# ---------------------------------------------------------------------------
# Public views (any visitor / any logged-in role can browse)
# ---------------------------------------------------------------------------
def job_list_view(request):
    """
    Public job listing with search (title / company / skills) and filters
    (location, category, job type, salary range) — MODULE 4.
    """
    filter_form = JobFilterForm(request.GET or None)
    jobs_qs = Job.objects.filter(is_active=True).select_related("recruiter__recruiter_profile")

    if filter_form.is_valid():
        data = filter_form.cleaned_data

        if data.get("q"):
            q = data["q"]
            jobs_qs = jobs_qs.filter(
                Q(title__icontains=q)
                | Q(description__icontains=q)
                | Q(requirements__icontains=q)
                | Q(recruiter__recruiter_profile__company_name__icontains=q)
            )

        if data.get("location"):
            jobs_qs = jobs_qs.filter(location__icontains=data["location"])

        if data.get("category"):
            jobs_qs = jobs_qs.filter(category=data["category"])

        if data.get("job_type"):
            jobs_qs = jobs_qs.filter(job_type=data["job_type"])

        # Salary range overlap: include jobs whose own range overlaps the
        # requested range. Jobs with an undisclosed bound are treated as
        # open-ended on that side rather than excluded.
        if data.get("salary_min"):
            jobs_qs = jobs_qs.filter(
                Q(salary_max__gte=data["salary_min"]) | Q(salary_max__isnull=True)
            )
        if data.get("salary_max"):
            jobs_qs = jobs_qs.filter(
                Q(salary_min__lte=data["salary_max"]) | Q(salary_min__isnull=True)
            )

    jobs_qs = [job for job in jobs_qs if not job.is_expired]  # is_expired is a Python property

    paginator = Paginator(jobs_qs, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    # Preserve filters across pagination links
    querystring = request.GET.copy()
    querystring.pop("page", None)

    return render(request, "jobs/job_list.html", {
        "page_obj": page_obj,
        "filter_form": filter_form,
        "querystring": querystring.urlencode(),
        "result_count": len(jobs_qs),
    })


def job_detail_view(request, pk):
    job = get_object_or_404(Job, pk=pk)
    can_manage = request.user.is_authenticated and job.recruiter_id == request.user.id

    is_saved = False
    if request.user.is_authenticated and request.user.is_job_seeker and apps.is_installed("savedjobs"):
        SavedJob = apps.get_model("savedjobs", "SavedJob")
        is_saved = SavedJob.objects.filter(user=request.user, job=job).exists()

    match_result = None
    if compute_match_score and request.user.is_authenticated and request.user.is_job_seeker:
        match_result = compute_match_score(request.user, job)

    return render(request, "jobs/job_detail.html", {
        "job": job, "can_manage": can_manage, "is_saved": is_saved, "match_result": match_result,
    })


# ---------------------------------------------------------------------------
# Recruiter-only: manage own jobs
# ---------------------------------------------------------------------------
def _owns_job_or_403(job, user):
    if job.recruiter_id != user.id:
        return HttpResponseForbidden("You don't have permission to manage this job.")
    return None


@login_required
@role_required(User.Role.RECRUITER)
def my_jobs_view(request):
    jobs = Job.objects.filter(recruiter=request.user)
    return render(request, "jobs/my_jobs.html", {"jobs": jobs})


@login_required
@role_required(User.Role.RECRUITER)
def job_create_view(request):
    profile = request.user.recruiter_profile
    if profile.verification_status != profile.VerificationStatus.VERIFIED:
        messages.error(
            request,
            "Your recruiter account must be verified before you can post jobs. "
            f"Current status: {profile.get_verification_status_display()}.",
        )
        return redirect("jobs:my_jobs")

    if request.method == "POST":
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.recruiter = request.user
            job.save()
            messages.success(request, f'"{job.title}" has been posted.')
            return redirect("jobs:my_jobs")
    else:
        form = JobForm(initial={"expiration_date": None})

    return render(request, "jobs/job_form.html", {"form": form, "mode": "create"})


@login_required
@role_required(User.Role.RECRUITER)
def job_update_view(request, pk):
    job = get_object_or_404(Job, pk=pk)
    forbidden = _owns_job_or_403(job, request.user)
    if forbidden:
        return forbidden

    if request.method == "POST":
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{job.title}" has been updated.')
            return redirect("jobs:my_jobs")
    else:
        form = JobForm(instance=job)

    return render(request, "jobs/job_form.html", {"form": form, "mode": "edit", "job": job})


@login_required
@role_required(User.Role.RECRUITER)
def job_delete_view(request, pk):
    job = get_object_or_404(Job, pk=pk)
    forbidden = _owns_job_or_403(job, request.user)
    if forbidden:
        return forbidden

    if request.method == "POST":
        title = job.title
        job.delete()
        messages.info(request, f'"{title}" has been deleted.')
        return redirect("jobs:my_jobs")

    return render(request, "jobs/job_confirm_delete.html", {"job": job})
