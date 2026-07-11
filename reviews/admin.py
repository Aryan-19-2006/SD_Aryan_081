from django.contrib import admin
from .models import CompanyReview


@admin.register(CompanyReview)
class CompanyReviewAdmin(admin.ModelAdmin):
    list_display = ("recruiter", "reviewer", "rating", "created_at")
    list_filter = ("rating",)
    search_fields = ("recruiter__recruiter_profile__company_name", "reviewer__email")
    ordering = ("-created_at",)
