from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from accounts.models import User
from accounts.views import role_required

from .models import Recommendation
from .services import generate_recommendations


@login_required
@role_required(User.Role.JOB_SEEKER)
def recommendations_view(request):
    if request.method == "POST" or not Recommendation.objects.filter(user=request.user).exists():
        recommendations = generate_recommendations(request.user)
        if request.method == "POST":
            messages.success(request, "Recommendations refreshed.")
    else:
        recommendations = (
            Recommendation.objects.filter(user=request.user)
            .select_related("job__recruiter__recruiter_profile")
            .order_by("-score")
        )

    return render(request, "recommendations/recommendations.html", {
        "recommendations": recommendations,
    })
