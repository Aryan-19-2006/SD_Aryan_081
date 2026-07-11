from django.contrib import admin
from .models import ResumeData, ResumeTemplate, Project, ResumeBuilderProfile


@admin.register(ResumeData)
class ResumeDataAdmin(admin.ModelAdmin):
    list_display = ("user", "extracted_name", "extracted_email", "experience_years_guess", "analyzed_at")
    search_fields = ("user__email", "extracted_name", "extracted_skills")


@admin.register(ResumeTemplate)
class ResumeTemplateAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "description")


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "order")
    search_fields = ("title", "user__email")


@admin.register(ResumeBuilderProfile)
class ResumeBuilderProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "template", "updated_at")
