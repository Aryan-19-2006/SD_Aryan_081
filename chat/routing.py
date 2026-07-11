"""
MODULE 14: Real-time Chat — WebSocket routing.
Wired into careersync/asgi.py's ProtocolTypeRouter.
"""

from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r"^ws/chat/(?P<application_id>\d+)/$", consumers.ChatConsumer.as_asgi()),
]
