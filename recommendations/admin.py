from django.contrib import admin
from .models import Recommendation


@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ("user", "job", "score", "generated_at")
    list_filter = ("score",)
    search_fields = ("user__email", "job__title")
    ordering = ("-score",)
