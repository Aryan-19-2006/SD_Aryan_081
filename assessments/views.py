"""
MODULE 15: Skill Assessment System — views

Covers:
    - List available tests (by category)
    - Take a test (radio-button MCQ form, graded on submit)
    - View a result (with computed rank)
    - Leaderboard per assessment (best score per user)
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Max
from django.shortcuts import render, redirect, get_object_or_404

from accounts.models import User
from accounts.views import role_required

from .models import SkillAssessment, AssessmentResult


@login_required
@role_required(User.Role.JOB_SEEKER)
def assessment_list_view(request):
    assessments = SkillAssessment.objects.filter(is_active=True).prefetch_related("questions")
    my_best_scores = {
        r["assessment_id"]: r["best"]
        for r in AssessmentResult.objects.filter(user=request.user)
        .values("assessment_id")
        .annotate(best=Max("score_percent"))
    }
    return render(request, "assessments/assessment_list.html", {
        "assessments": assessments,
        "my_best_scores": my_best_scores,
    })


@login_required
@role_required(User.Role.JOB_SEEKER)
def take_assessment_view(request, assessment_id):
    assessment = get_object_or_404(SkillAssessment, pk=assessment_id, is_active=True)
    questions = list(assessment.questions.all())

    if not questions:
        messages.error(request, "This assessment doesn't have any questions yet.")
        return redirect("assessments:list")

    if request.method == "POST":
        correct = 0
        for question in questions:
            submitted = request.POST.get(f"question_{question.id}")
            if submitted == question.correct_option:
                correct += 1

        total = len(questions)
        score_percent = round((correct / total) * 100, 1)

        result = AssessmentResult.objects.create(
            user=request.user,
            assessment=assessment,
            correct_answers=correct,
            total_questions=total,
            score_percent=score_percent,
        )
        return redirect("assessments:result", result_id=result.pk)

    return render(request, "assessments/take_assessment.html", {
        "assessment": assessment, "questions": questions,
    })


@login_required
@role_required(User.Role.JOB_SEEKER)
def result_view(request, result_id):
    result = get_object_or_404(AssessmentResult, pk=result_id, user=request.user)

    # Rank among the best score per user for this assessment, computed live.
    best_per_user = (
        AssessmentResult.objects.filter(assessment=result.assessment)
        .values("user_id")
        .annotate(best=Max("score_percent"))
    )
    better_count = sum(1 for row in best_per_user if row["best"] > result.score_percent)
    rank = better_count + 1
    total_participants = best_per_user.count()

    return render(request, "assessments/result.html", {
        "result": result, "rank": rank, "total_participants": total_participants,
    })


@login_required
@role_required(User.Role.JOB_SEEKER)
def leaderboard_view(request, assessment_id):
    assessment = get_object_or_404(SkillAssessment, pk=assessment_id)
    best_per_user = (
        AssessmentResult.objects.filter(assessment=assessment)
        .values("user_id", "user__first_name", "user__last_name", "user__email")
        .annotate(best=Max("score_percent"))
        .order_by("-best")[:20]
    )
    return render(request, "assessments/leaderboard.html", {
        "assessment": assessment, "leaderboard": best_per_user,
    })
