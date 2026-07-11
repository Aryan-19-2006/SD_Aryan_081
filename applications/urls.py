from django.urls import path
from . import views

app_name = "applications"

urlpatterns = [
    # Job Seeker
    path("apply/<int:job_id>/", views.apply_view, name="apply"),
    path("withdraw/<int:pk>/", views.withdraw_view, name="withdraw"),

    # Recruiter
    path("job/<int:job_id>/applicants/", views.job_applicants_view, name="job_applicants"),
    path("status/<int:pk>/update/", views.update_status_view, name="update_status"),
]
