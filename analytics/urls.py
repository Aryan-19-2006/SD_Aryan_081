from django.urls import path
from . import views

app_name = "analytics"

urlpatterns = [
    path("admin/", views.admin_dashboard_view, name="admin_dashboard"),
    path("recruiter/", views.recruiter_analytics_view, name="recruiter_analytics"),
]
