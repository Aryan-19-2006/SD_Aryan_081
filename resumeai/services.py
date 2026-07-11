"""
MODULE 12: Resume Match Score — NLP comparison of resume skills vs. job
requirements.

Deliberately kept as an explainable skill-coverage metric (matched skills /
total job skills) rather than a black-box similarity model — the spec asks
for a match *percentage* with a clear "why", and this lets the UI show
exactly which skills matched and which are missing. Reuses Module 10/11's
skill keyword extractor so all three modules agree on what counts as a
"skill" mention.
"""

from django.apps import apps

from .extraction import extract_skills


def _get_resume_skill_set(user) -> set:
    profile = user.jobseeker_profile
    skills = {s.strip().lower() for s in profile.skills.split(",") if s.strip()}

    if apps.is_installed("resumeai"):
        from .models import ResumeData
        resume_data = ResumeData.objects.filter(user=user).first()
        if resume_data and resume_data.extracted_skills:
            skills |= {s.strip().lower() for s in resume_data.extracted_skills.split(",") if s.strip()}

    return skills


def compute_match_score(user, job) -> dict:
    """
    Returns:
        {
            "percentage": float (0-100),
            "matched_skills": [...],
            "missing_skills": [...],
            "job_skills_detected": [...],
        }
    """
    job_text = f"{job.title} {job.description} {job.requirements}"
    job_skills = {s.lower() for s in extract_skills(job_text)}
    resume_skills = _get_resume_skill_set(user)

    if not job_skills:
        return {
            "percentage": None,  # not enough signal in the job posting to score against
            "matched_skills": [],
            "missing_skills": [],
            "job_skills_detected": [],
        }

    matched = job_skills & resume_skills
    missing = job_skills - resume_skills
    percentage = round((len(matched) / len(job_skills)) * 100, 1)

    return {
        "percentage": percentage,
        "matched_skills": sorted(s.title() for s in matched),
        "missing_skills": sorted(s.title() for s in missing),
        "job_skills_detected": sorted(s.title() for s in job_skills),
    }
