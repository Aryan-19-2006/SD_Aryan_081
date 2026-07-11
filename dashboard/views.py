from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from accounts.models import User
from accounts.views import role_required

from .services import get_recruiter_stats, get_recent_jobs, get_recent_applicants


@login_required
@role_required(User.Role.RECRUITER)
def recruiter_dashboard_view(request):
    stats = get_recruiter_stats(request.user)
    recent_jobs = get_recent_jobs(request.user)
    recent_applicants = get_recent_applicants(request.user)

    return render(request, "dashboard/recruiter_dashboard.html", {
        "stats": stats,
        "recent_jobs": recent_jobs,
        "recent_applicants": recent_applicants,
    })
