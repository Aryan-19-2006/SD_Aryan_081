from django.urls import path
from . import views

app_name = "resumeai"

urlpatterns = [
    path("analyze/", views.analyze_resume_view, name="analysis"),
    path("autofill/", views.autofill_profile_view, name="autofill"),
    path("match/<int:job_id>/", views.match_score_view, name="match_score"),

    # Module 18: Resume Builder
    path("builder/", views.builder_home_view, name="builder"),
    path("builder/download/", views.download_resume_pdf_view, name="builder_download"),
    path("builder/projects/add/", views.project_create_view, name="project_create"),
    path("builder/projects/<int:pk>/edit/", views.project_update_view, name="project_update"),
    path("builder/projects/<int:pk>/delete/", views.project_delete_view, name="project_delete"),
]
