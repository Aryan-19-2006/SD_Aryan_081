"""
MODULE 11: Job Recommendation System — scoring engine

Content-based recommendation using three signals, weighted:

    1. Skill overlap (65%)   — job seeker's skills (profile + Module 10's
       extracted resume skills) vs. skills detected in the job's own text
       (reuses Module 10's keyword extractor — no separate skill taxonomy
       to maintain).
    2. Category affinity (20%) — jobs in categories the seeker has applied
       to before rank higher (signals real interest, not just skill match).
    3. Education relevance (15%) — a lightweight keyword check between the
       seeker's education text and the job's category.

No external ML dependency required — deliberately kept as transparent,
explainable scoring rather than a black-box model, so a recommendation's
score is easy to reason about and to unit test.
"""

from collections import Counter
from decimal import Decimal

from django.apps import apps

from jobs.models import Job
from applications.models import Application
from resumeai.extraction import extract_skills

from .models import Recommendation

SKILL_WEIGHT = 65
CATEGORY_WEIGHT = 20
EDUCATION_WEIGHT = 15

TECHNICAL_CATEGORIES = {Job.Category.SOFTWARE, Job.Category.DATA}
TECHNICAL_EDUCATION_KEYWORDS = ["computer", "software", "information technology", "engineering", "b.tech", "cs", "it"]


def _get_user_skill_set(user) -> set:
    profile = user.jobseeker_profile
    skills = {s.strip().lower() for s in profile.skills.split(",") if s.strip()}

    if apps.is_installed("resumeai"):
        ResumeData = apps.get_model("resumeai", "ResumeData")
        resume_data = ResumeData.objects.filter(user=user).first()
        if resume_data and resume_data.extracted_skills:
            skills |= {s.strip().lower() for s in resume_data.extracted_skills.split(",") if s.strip()}

    return skills


def _get_category_weights(user) -> Counter:
    categories = (
        Application.objects.filter(applicant=user)
        .exclude(status=Application.Status.WITHDRAWN)
        .values_list("job__category", flat=True)
    )
    return Counter(categories)


def _score_job(job, user_skills, category_weights, education_text) -> Decimal:
    # 1. Skill overlap
    job_text = f"{job.title} {job.description} {job.requirements}"
    job_skills = {s.lower() for s in extract_skills(job_text)}
    skill_score = 0.0
    if job_skills:
        overlap = len(user_skills & job_skills) / len(job_skills)
        skill_score = overlap * SKILL_WEIGHT

    # 2. Category affinity
    category_score = 0.0
    if category_weights:
        max_count = max(category_weights.values())
        category_score = (category_weights.get(job.category, 0) / max_count) * CATEGORY_WEIGHT

    # 3. Education relevance (lightweight keyword heuristic)
    education_score = 0.0
    if education_text and job.category in TECHNICAL_CATEGORIES:
        if any(keyword in education_text for keyword in TECHNICAL_EDUCATION_KEYWORDS):
            education_score = EDUCATION_WEIGHT

    total = min(skill_score + category_score + education_score, 100)
    return Decimal(str(round(total, 1)))


def generate_recommendations(user, limit=20):
    """
    Recomputes and persists recommendations for a job seeker. Excludes jobs
    already applied to. Returns the freshly generated queryset, ordered by
    score descending.
    """
    user_skills = _get_user_skill_set(user)
    category_weights = _get_category_weights(user)
    education_text = (user.jobseeker_profile.education or "").lower()

    applied_job_ids = set(
        Application.objects.filter(applicant=user).values_list("job_id", flat=True)
    )

    live_jobs = [
        job for job in Job.objects.filter(is_active=True).exclude(id__in=applied_job_ids)
        if job.is_live
    ]

    scored = [
        (job, _score_job(job, user_skills, category_weights, education_text))
        for job in live_jobs
    ]
    scored.sort(key=lambda pair: pair[1], reverse=True)
    top = scored[:limit]

    Recommendation.objects.filter(user=user).delete()
    Recommendation.objects.bulk_create([
        Recommendation(user=user, job=job, score=score) for job, score in top
    ])

    return Recommendation.objects.filter(user=user).select_related(
        "job__recruiter__recruiter_profile"
    ).order_by("-score")
