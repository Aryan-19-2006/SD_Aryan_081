from django.urls import path
from . import views

app_name = "reviews"

urlpatterns = [
    path("company/<int:recruiter_id>/", views.company_reviews_view, name="company_reviews"),
    path("company/<int:recruiter_id>/write/", views.review_edit_view, name="review_edit"),
    path("<int:pk>/delete/", views.review_delete_view, name="review_delete"),
]
