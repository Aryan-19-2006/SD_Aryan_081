from django.contrib import admin
from .models import SkillAssessment, Question, AssessmentResult


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1


@admin.register(SkillAssessment)
class SkillAssessmentAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "duration_minutes", "passing_score_percent", "is_active", "total_questions")
    list_filter = ("category", "is_active")
    inlines = [QuestionInline]


@admin.register(AssessmentResult)
class AssessmentResultAdmin(admin.ModelAdmin):
    list_display = ("user", "assessment", "score_percent", "correct_answers", "total_questions", "taken_at")
    list_filter = ("assessment",)
    search_fields = ("user__email", "assessment__title")
    ordering = ("-taken_at",)
