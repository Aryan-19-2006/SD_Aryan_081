"""
MODULE 19: Analytics Dashboard — views

Covers:
    - Admin dashboard: Total Users, Total Jobs, Applications, Recruiters,
      Hiring Trends (line chart, last 6 months)
    - Recruiter dashboard: Applicants Per Job, Monthly Hiring, Job Performance

All chart data is aggregated server-side with Django's ORM and handed to
the template as JSON strings for Chart.js to render client-side.
"""

import json
from collections import Counter
from datetime import timedelta

from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import render
from django.utils import timezone
from django.utils.timezone import localtime

from accounts.models import User
from accounts.views import role_required
from jobs.models import Job
from applications.models import Application


@staff_member_required
def admin_dashboard_view(request):
    total_users = User.objects.count()
    total_jobs = Job.objects.count()
    total_applications = Application.objects.count()
    total_recruiters = User.objects.filter(role=User.Role.RECRUITER).count()

    since = timezone.now() - timedelta(days=180)
    selected_apps = Application.objects.filter(
        status=Application.Status.SELECTED, updated_at__gte=since
    ).values_list("updated_at", flat=True)

    counts = Counter()
    for dt in selected_apps:
        local_dt = localtime(dt)
        month_start = local_dt.date().replace(day=1)
        counts[month_start] += 1

    sorted_months = sorted(counts.keys())
    hiring_trend_labels = [m.strftime("%b %Y") for m in sorted_months]
    hiring_trend_data = [counts[m] for m in sorted_months]

    return render(request, "analytics/admin_dashboard.html", {
        "total_users": total_users,
        "total_jobs": total_jobs,
        "total_applications": total_applications,
        "total_recruiters": total_recruiters,
        "hiring_trend_labels": json.dumps(hiring_trend_labels),
        "hiring_trend_data": json.dumps(hiring_trend_data),
    })


@login_required
@role_required(User.Role.RECRUITER)
def recruiter_analytics_view(request):
    jobs = Job.objects.filter(recruiter=request.user)

    # Applicants per job (top 10 by volume)
    applicants_per_job = (
        jobs.annotate(applicant_count=Count("applications"))
        .values("title", "applicant_count")
        .order_by("-applicant_count")[:10]
    )
    job_labels = [j["title"] for j in applicants_per_job]
    job_data = [j["applicant_count"] for j in applicants_per_job]

    # Monthly hiring (SELECTED applications over the last year)
    since = timezone.now() - timedelta(days=365)
    monthly_apps = Application.objects.filter(
        job__recruiter=request.user, status=Application.Status.SELECTED, updated_at__gte=since
    ).values_list("updated_at", flat=True)

    monthly_counts = Counter()
    for dt in monthly_apps:
        local_dt = localtime(dt)
        month_start = local_dt.date().replace(day=1)
        monthly_counts[month_start] += 1

    sorted_monthly_months = sorted(monthly_counts.keys())
    monthly_labels = [m.strftime("%b %Y") for m in sorted_monthly_months]
    monthly_data = [monthly_counts[m] for m in sorted_monthly_months]

    # Job performance: applications received vs. candidates selected, per job
    selected_by_job = {
        row["job_id"]: row["count"]
        for row in Application.objects.filter(job__recruiter=request.user, status=Application.Status.SELECTED)
        .values("job_id")
        .annotate(count=Count("id"))
    }
    perf_labels, perf_applied, perf_selected = [], [], []
    for job in jobs:
        perf_labels.append(job.title)
        perf_applied.append(job.applications.exclude(status=Application.Status.WITHDRAWN).count())
        perf_selected.append(selected_by_job.get(job.id, 0))

    return render(request, "analytics/recruiter_analytics.html", {
        "job_labels": json.dumps(job_labels),
        "job_data": json.dumps(job_data),
        "monthly_labels": json.dumps(monthly_labels),
        "monthly_data": json.dumps(monthly_data),
        "perf_labels": json.dumps(perf_labels),
        "perf_applied": json.dumps(perf_applied),
        "perf_selected": json.dumps(perf_selected),
        "has_jobs": jobs.exists(),
    })
