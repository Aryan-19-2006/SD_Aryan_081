from django.contrib import admin
from .models import Notification, JobAlert


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "notification_type", "is_read", "created_at")
    list_filter = ("notification_type", "is_read")
    search_fields = ("user__email", "title")
    ordering = ("-created_at",)


@admin.register(JobAlert)
class JobAlertAdmin(admin.ModelAdmin):
    list_display = ("user", "keyword", "category", "location", "job_type", "is_active")
    list_filter = ("category", "job_type", "is_active")
    search_fields = ("user__email", "keyword")
