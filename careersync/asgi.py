"""
ASGI config for careersync.

MODULE 14: Real-time Chat replaces the plain Django ASGI app with a
ProtocolTypeRouter — HTTP requests still go straight to Django, WebSocket
connections (chat) are routed through Channels' URLRouter, wrapped in
AuthMiddlewareStack so `self.scope["user"]` is populated in consumers.py
from the same session-based auth as the rest of the site.

IMPORTANT: get_asgi_application() MUST run before importing anything that
touches Django models (chat.routing imports consumers.py, which imports
models) — this populates Django's app registry first. Importing in the
wrong order raises AppRegistryNotReady.
"""

import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "careersync.settings")

from django.core.asgi import get_asgi_application
django_asgi_app = get_asgi_application()  # noqa: E402 — must run before Channels imports below

from channels.routing import ProtocolTypeRouter, URLRouter  # noqa: E402
from channels.auth import AuthMiddlewareStack  # noqa: E402
from channels.security.websocket import AllowedHostsOriginValidator  # noqa: E402
import chat.routing  # noqa: E402

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": AllowedHostsOriginValidator(
        AuthMiddlewareStack(
            URLRouter(chat.routing.websocket_urlpatterns)
        )
    ),
})
