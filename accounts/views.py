"""
MODULE 1: Authentication & User Management — views

Covers:
    - Registration (Job Seeker / Recruiter)
    - Login / Logout (email-based)
    - Password reset (Django's built-in flow, email backend configurable)
    - Profile view/edit (role-aware)
    - Role-based access control via a small decorator
"""

from functools import wraps

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import (
    PasswordResetView, PasswordResetDoneView,
    PasswordResetConfirmView, PasswordResetCompleteView,
)
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views import View

from .forms import (
    JobSeekerRegisterForm, RecruiterRegisterForm, EmailLoginForm,
    JobSeekerProfileForm, RecruiterProfileForm, UserBasicInfoForm,
)
from .models import User


# ---------------------------------------------------------------------------
# Role-based access control decorator
# ---------------------------------------------------------------------------
def role_required(*roles):
    """
    Usage: @role_required(User.Role.RECRUITER)
    Redirects non-matching, authenticated users away with an error message.
    Unauthenticated users are sent to login by @login_required (apply both).
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if request.user.role not in roles:
                messages.error(request, "You don't have permission to access that page.")
                return redirect("accounts:profile")
            return view_func(request, *args, **kwargs)
        return _wrapped
    return decorator


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------
def register_choice(request):
    """Landing page: choose Job Seeker or Recruiter registration."""
    return render(request, "accounts/register_choice.html")


class JobSeekerRegisterView(View):
    template_name = "accounts/register_jobseeker.html"

    def get(self, request):
        return render(request, self.template_name, {"form": JobSeekerRegisterForm()})

    def post(self, request):
        form = JobSeekerRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome to careersync! Your job seeker account is ready.")
            return redirect("jobseeker:dashboard")
        return render(request, self.template_name, {"form": form})


class RecruiterRegisterView(View):
    template_name = "accounts/register_recruiter.html"

    def get(self, request):
        return render(request, self.template_name, {"form": RecruiterRegisterForm()})

    def post(self, request):
        form = RecruiterRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome to careersync! Your recruiter account is ready.")
            return redirect("dashboard:recruiter_dashboard")
        return render(request, self.template_name, {"form": form})


# ---------------------------------------------------------------------------
# Login / Logout
# ---------------------------------------------------------------------------
class EmailLoginView(View):
    template_name = "accounts/login.html"

    def get(self, request):
        if request.user.is_authenticated:
            return redirect("accounts:profile")
        return render(request, self.template_name, {"form": EmailLoginForm()})

    def post(self, request):
        form = EmailLoginForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, f"Welcome back, {request.user.first_name or request.user.email}!")
            next_url = request.GET.get("next")
            if next_url:
                return redirect(next_url)
            if request.user.is_job_seeker:
                return redirect("jobseeker:dashboard")
            if request.user.is_recruiter:
                return redirect("dashboard:recruiter_dashboard")
            return redirect("accounts:profile")
        messages.error(request, "Invalid email or password.")
        return render(request, self.template_name, {"form": form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You've been logged out.")
    return redirect("accounts:login")


# ---------------------------------------------------------------------------
# Password Reset (Django's built-in class-based views, wired to our templates)
# ---------------------------------------------------------------------------
class CBPasswordResetView(PasswordResetView):
    template_name = "accounts/password_reset.html"
    email_template_name = "accounts/password_reset_email.html"
    subject_template_name = "accounts/password_reset_subject.txt"
    success_url = reverse_lazy("accounts:password_reset_done")


class CBPasswordResetDoneView(PasswordResetDoneView):
    template_name = "accounts/password_reset_done.html"


class CBPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "accounts/password_reset_confirm.html"
    success_url = reverse_lazy("accounts:password_reset_complete")


class CBPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = "accounts/password_reset_complete.html"


# ---------------------------------------------------------------------------
# Profile
# ---------------------------------------------------------------------------
@login_required
def profile_view(request):
    """Role-aware profile view/edit — renders a different form per role."""
    user = request.user

    if user.is_job_seeker:
        profile = user.jobseeker_profile
        profile_form_cls = JobSeekerProfileForm
    elif user.is_recruiter:
        profile = user.recruiter_profile
        profile_form_cls = RecruiterProfileForm
    else:
        profile = None
        profile_form_cls = None

    if request.method == "POST":
        basic_form = UserBasicInfoForm(request.POST, instance=user)
        profile_form = (
            profile_form_cls(request.POST, request.FILES, instance=profile)
            if profile_form_cls else None
        )
        forms_valid = basic_form.is_valid() and (profile_form is None or profile_form.is_valid())
        if forms_valid:
            basic_form.save()
            if profile_form:
                profile_form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect("accounts:profile")
    else:
        basic_form = UserBasicInfoForm(instance=user)
        profile_form = profile_form_cls(instance=profile) if profile_form_cls else None

    return render(request, "accounts/profile.html", {
        "basic_form": basic_form,
        "profile_form": profile_form,
        "profile": profile,
    })
