"""
MODULE 8: Company Reviews — views

Covers:
    - Company reviews list (public) + average rating
    - Add / edit own review (job seeker, upsert on the unique pair)
    - Delete own review
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404

from accounts.models import User
from accounts.views import role_required

from .models import CompanyReview
from .forms import CompanyReviewForm


def company_reviews_view(request, recruiter_id):
    recruiter = get_object_or_404(User, pk=recruiter_id, role=User.Role.RECRUITER)
    reviews = CompanyReview.objects.filter(recruiter=recruiter).select_related("reviewer")

    summary = reviews.aggregate(avg_rating=Avg("rating"), total=Count("id"))

    my_review = None
    if request.user.is_authenticated and request.user.is_job_seeker:
        my_review = reviews.filter(reviewer=request.user).first()

    return render(request, "reviews/company_reviews.html", {
        "recruiter": recruiter,
        "reviews": reviews.exclude(reviewer=request.user) if request.user.is_authenticated else reviews,
        "summary": summary,
        "my_review": my_review,
    })


@login_required
@role_required(User.Role.JOB_SEEKER)
def review_edit_view(request, recruiter_id):
    recruiter = get_object_or_404(User, pk=recruiter_id, role=User.Role.RECRUITER)
    instance = CompanyReview.objects.filter(recruiter=recruiter, reviewer=request.user).first()

    if request.method == "POST":
        form = CompanyReviewForm(request.POST, instance=instance)
        if form.is_valid():
            review = form.save(commit=False)
            review.recruiter = recruiter
            review.reviewer = request.user
            review.save()
            messages.success(request, "Your review has been saved.")
            return redirect("reviews:company_reviews", recruiter_id=recruiter.pk)
    else:
        form = CompanyReviewForm(instance=instance)

    return render(request, "reviews/review_form.html", {
        "form": form, "recruiter": recruiter, "editing": instance is not None,
    })


@login_required
@role_required(User.Role.JOB_SEEKER)
def review_delete_view(request, pk):
    review = get_object_or_404(CompanyReview, pk=pk)
    if review.reviewer_id != request.user.id:
        return HttpResponseForbidden("You don't have permission to delete this review.")

    recruiter_id = review.recruiter_id
    if request.method == "POST":
        review.delete()
        messages.info(request, "Your review has been deleted.")
        return redirect("reviews:company_reviews", recruiter_id=recruiter_id)

    return render(request, "reviews/review_confirm_delete.html", {"review": review})
