from django.contrib import admin
from .models import Interview


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ("application", "scheduled_date", "scheduled_time", "status")
    list_filter = ("status", "scheduled_date")
    search_fields = ("application__applicant__email", "application__job__title")
    ordering = ("scheduled_date", "scheduled_time")
