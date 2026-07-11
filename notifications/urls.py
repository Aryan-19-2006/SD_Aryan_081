from django.urls import path
from . import views

app_name = "notifications"

urlpatterns = [
    path("", views.notification_list_view, name="list"),
    path("<int:pk>/read/", views.mark_read_view, name="mark_read"),
    path("mark-all-read/", views.mark_all_read_view, name="mark_all_read"),

    path("job-alerts/", views.job_alert_list_view, name="job_alerts"),
    path("job-alerts/create/", views.job_alert_create_view, name="job_alert_create"),
    path("job-alerts/<int:pk>/delete/", views.job_alert_delete_view, name="job_alert_delete"),
]
