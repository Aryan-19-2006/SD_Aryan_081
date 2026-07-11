from django.urls import path
from . import views

app_name = "jobs"

urlpatterns = [
    # Public
    path("", views.job_list_view, name="job_list"),
    path("<int:pk>/", views.job_detail_view, name="job_detail"),

    # Recruiter management
    path("manage/mine/", views.my_jobs_view, name="my_jobs"),
    path("manage/create/", views.job_create_view, name="job_create"),
    path("manage/<int:pk>/edit/", views.job_update_view, name="job_update"),
    path("manage/<int:pk>/delete/", views.job_delete_view, name="job_delete"),
]
