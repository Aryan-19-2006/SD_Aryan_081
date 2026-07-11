from django.contrib import admin
from .models import Message


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("application", "sender", "content", "timestamp", "is_read")
    list_filter = ("is_read",)
    search_fields = ("sender__email", "content")
    ordering = ("-timestamp",)
