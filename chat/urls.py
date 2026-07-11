from django.urls import path
from . import views

app_name = "chat"

urlpatterns = [
    path("", views.inbox_view, name="inbox"),
    path("<int:application_id>/", views.chat_room_view, name="room"),
]
