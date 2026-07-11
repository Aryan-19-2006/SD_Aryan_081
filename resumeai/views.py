"""
MODULE 10: Resume Analyzer — views
MODULE 18: Resume Builder — views (see bottom of file)
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404

from accounts.models import User
from accounts.views import role_required
from jobs.models import Job

from .models import ResumeData, ResumeBuilderProfile, ResumeTemplate, Project
from .extraction import extract_text, analyze_resume_text, ResumeParsingError
from .services import compute_match_score
from .forms import ResumeBuilderProfileForm, ProjectForm
from .pdf_builder import generate_resume_pdf, ResumeBuilderError


@login_required
@role_required(User.Role.JOB_SEEKER)
def analyze_resume_view(request):
    profile = request.user.jobseeker_profile

    if not profile.resume:
        messages.error(request, "Upload a resume first before running the analyzer.")
        return redirect("jobseeker:resume_upload")

    if request.method == "POST":
        try:
            text = extract_text(profile.resume)
            result = analyze_resume_text(text)
        except ResumeParsingError as exc:
            messages.error(request, str(exc))
            return redirect("resumeai:analysis")

        resume_data, _ = ResumeData.objects.update_or_create(
            user=request.user,
            defaults={
                "extracted_name": result["name"],
                "extracted_email": result["email"],
                "extracted_phone": result["phone"],
                "extracted_skills": ", ".join(result["skills"]),
                "extracted_education": result["education"],
                "extracted_experience": result["experience"],
                "experience_years_guess": result["experience_years"],
                "raw_text": text,
            },
        )
        messages.success(request, "Resume analyzed successfully!")
        return redirect("resumeai:analysis")

    resume_data = ResumeData.objects.filter(user=request.user).first()
    return render(request, "resumeai/analysis.html", {"resume_data": resume_data})


@login_required
@role_required(User.Role.JOB_SEEKER)
def autofill_profile_view(request):
    resume_data = ResumeData.objects.filter(user=request.user).first()
    if not resume_data:
        messages.error(request, "Analyze your resume first.")
        return redirect("resumeai:analysis")

    if request.method == "POST":
        profile = request.user.jobseeker_profile
        user = request.user

        if resume_data.extracted_skills:
            profile.skills = resume_data.extracted_skills
        if resume_data.extracted_education:
            profile.education = resume_data.extracted_education
        if resume_data.experience_years_guess is not None:
            profile.experience_years = resume_data.experience_years_guess
        profile.save()

        # Only fill name/phone if the user hasn't already set them
        updated_user_fields = []
        if resume_data.extracted_phone and not user.phone:
            user.phone = resume_data.extracted_phone
            updated_user_fields.append("phone")
        if updated_user_fields:
            user.save(update_fields=updated_user_fields)

        messages.success(request, "Profile auto-filled from your resume.")
        return redirect("accounts:profile")

    return redirect("resumeai:analysis")


@login_required
@role_required(User.Role.JOB_SEEKER)
def match_score_view(request, job_id):
    job = get_object_or_404(Job, pk=job_id)
    result = compute_match_score(request.user, job)
    return render(request, "resumeai/match_score.html", {"job": job, "result": result})


# =============================================================================
# MODULE 18: Resume Builder — views
# =============================================================================

@login_required
@role_required(User.Role.JOB_SEEKER)
def builder_home_view(request):
    builder_profile, _ = ResumeBuilderProfile.objects.get_or_create(user=request.user)
    projects = Project.objects.filter(user=request.user)

    if request.method == "POST":
        form = ResumeBuilderProfileForm(request.POST, instance=builder_profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Resume details saved.")
            return redirect("resumeai:builder")
    else:
        form = ResumeBuilderProfileForm(instance=builder_profile)

    return render(request, "resumeai/builder_home.html", {
        "form": form, "projects": projects, "builder_profile": builder_profile,
    })


@login_required
@role_required(User.Role.JOB_SEEKER)
def download_resume_pdf_view(request):
    builder_profile, _ = ResumeBuilderProfile.objects.get_or_create(user=request.user)
    projects = Project.objects.filter(user=request.user)
    template_slug = builder_profile.template.slug if builder_profile.template else "modern"

    try:
        pdf_buffer = generate_resume_pdf(request.user, projects, template_slug)
    except ResumeBuilderError as exc:
        messages.error(request, str(exc))
        return redirect("resumeai:builder")

    response = HttpResponse(pdf_buffer.read(), content_type="application/pdf")
    filename = f"{request.user.get_full_name() or request.user.email}_resume.pdf".replace(" ", "_")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response


@login_required
@role_required(User.Role.JOB_SEEKER)
def project_create_view(request):
    if request.method == "POST":
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.user = request.user
            project.save()
            messages.success(request, f'"{project.title}" added.')
            return redirect("resumeai:builder")
    else:
        form = ProjectForm()
    return render(request, "resumeai/project_form.html", {"form": form, "mode": "create"})


@login_required
@role_required(User.Role.JOB_SEEKER)
def project_update_view(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.user_id != request.user.id:
        return HttpResponseForbidden("You don't have permission to edit this project.")

    if request.method == "POST":
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{project.title}" updated.')
            return redirect("resumeai:builder")
    else:
        form = ProjectForm(instance=project)
    return render(request, "resumeai/project_form.html", {"form": form, "mode": "edit", "project": project})


@login_required
@role_required(User.Role.JOB_SEEKER)
def project_delete_view(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.user_id != request.user.id:
        return HttpResponseForbidden("You don't have permission to delete this project.")

    if request.method == "POST":
        title = project.title
        project.delete()
        messages.info(request, f'"{title}" removed.')
        return redirect("resumeai:builder")

    return render(request, "resumeai/project_confirm_delete.html", {"project": project})
