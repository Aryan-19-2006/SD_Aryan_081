from django.contrib import admin
from .models import Certificate


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "issuing_organization", "issue_date", "created_at")
    search_fields = ("title", "user__email", "issuing_organization")
    ordering = ("-created_at",)
