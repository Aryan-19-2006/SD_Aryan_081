from django.contrib import admin
from .models import Job


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ("title", "recruiter", "job_type", "category", "location", "is_active", "expiration_date", "created_at")
    list_filter = ("job_type", "category", "is_active")
    search_fields = ("title", "location", "recruiter__email", "recruiter__recruiter_profile__company_name")
    ordering = ("-created_at",)
