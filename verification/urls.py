from django.urls import path
from . import views

app_name = "verification"

urlpatterns = [
    path("", views.recruiter_verification_list_view, name="list"),
    path("<int:user_id>/history/", views.recruiter_history_view, name="history"),
    path("<int:user_id>/<str:action>/", views.recruiter_action_view, name="action"),
]
