from django.urls import path
from . import views

app_name = "interviews"

urlpatterns = [
    path("schedule/<int:application_id>/", views.schedule_interview_view, name="schedule"),
    path("mine/", views.my_interviews_view, name="my_interviews"),
    path("<int:pk>/confirm/", views.confirm_attendance_view, name="confirm"),
]
