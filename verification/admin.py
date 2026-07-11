from django.contrib import admin
from .models import RecruiterVerification


@admin.register(RecruiterVerification)
class RecruiterVerificationAdmin(admin.ModelAdmin):
    list_display = ("recruiter", "action", "reviewed_by", "created_at")
    list_filter = ("action",)
    search_fields = ("recruiter__email", "notes")
    ordering = ("-created_at",)
