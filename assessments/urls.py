from django.urls import path
from . import views

app_name = "assessments"

urlpatterns = [
    path("", views.assessment_list_view, name="list"),
    path("<int:assessment_id>/take/", views.take_assessment_view, name="take"),
    path("result/<int:result_id>/", views.result_view, name="result"),
    path("<int:assessment_id>/leaderboard/", views.leaderboard_view, name="leaderboard"),
]
