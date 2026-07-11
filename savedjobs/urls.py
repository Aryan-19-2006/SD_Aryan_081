from django.urls import path
from . import views

app_name = "savedjobs"

urlpatterns = [
    path("", views.saved_jobs_list_view, name="list"),
    path("toggle/<int:job_id>/", views.toggle_save_view, name="toggle"),
]
