from django.urls import path
from . import views

app_name = "certificates"

urlpatterns = [
    path("", views.certificate_list_view, name="list"),
    path("upload/", views.certificate_upload_view, name="upload"),
    path("<int:pk>/delete/", views.certificate_delete_view, name="delete"),
]
