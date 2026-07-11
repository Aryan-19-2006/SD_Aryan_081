from django.urls import path
from . import views

app_name = "jobseeker"

urlpatterns = [
    path("dashboard/", views.dashboard_view, name="dashboard"),
    path("resume/upload/", views.resume_upload_view, name="resume_upload"),
    path("resume/delete/", views.resume_delete_view, name="resume_delete"),
    path("applications/", views.applications_view, name="applications"),
]
