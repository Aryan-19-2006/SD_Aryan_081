"""
MODULE 14: Real-time Chat — WebSocket consumer

One room per Application (group name `chat_<application_id>`). On connect,
verifies the connecting user is either the applicant or the job's recruiter
before joining — everyone else is closed immediately.

NOTE on channel layer: settings.py ships with Channels' InMemoryChannelLayer,
which only works within a single process (fine for `runserver` / development
and for demos). For multi-worker production deployment, switch
CHANNEL_LAYERS to channels_redis.core.RedisChannelLayer (commented example
in settings.py) so all workers share the same group state.
"""

import json

from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.application_id = self.scope["url_route"]["kwargs"]["application_id"]
        self.room_group_name = f"chat_{self.application_id}"
        user = self.scope["user"]

        if not user.is_authenticated:
            await self.close()
            return

        allowed = await self._user_can_access(user, self.application_id)
        if not allowed:
            await self.close()
            return

        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

        await self.channel_layer.group_send(self.room_group_name, {
            "type": "presence_event",
            "user_id": user.id,
            "display_name": user.get_full_name() or user.email,
            "status": "online",
        })

    async def disconnect(self, close_code):
        room_group_name = getattr(self, "room_group_name", None)
        if not room_group_name:
            return

        await self.channel_layer.group_discard(room_group_name, self.channel_name)

        user = self.scope["user"]
        if user.is_authenticated:
            await self.channel_layer.group_send(room_group_name, {
                "type": "presence_event",
                "user_id": user.id,
                "display_name": user.get_full_name() or user.email,
                "status": "offline",
            })

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
        except (TypeError, ValueError):
            return

        content = (data.get("message") or "").strip()
        if not content:
            return

        user = self.scope["user"]
        saved = await self._save_message(user, self.application_id, content)

        await self.channel_layer.group_send(self.room_group_name, {
            "type": "chat_event",
            "message": content,
            "sender_id": user.id,
            "sender_name": user.get_full_name() or user.email,
            "timestamp": saved["timestamp"],
        })

    # -- group event handlers (dispatched by `type`) -----------------------
    async def chat_event(self, event):
        await self.send(text_data=json.dumps({
            "kind": "message",
            "message": event["message"],
            "sender_id": event["sender_id"],
            "sender_name": event["sender_name"],
            "timestamp": event["timestamp"],
        }))

    async def presence_event(self, event):
        await self.send(text_data=json.dumps({
            "kind": "presence",
            "user_id": event["user_id"],
            "display_name": event["display_name"],
            "status": event["status"],
        }))

    # -- DB access (sync ORM wrapped for async consumer) --------------------
    @database_sync_to_async
    def _user_can_access(self, user, application_id):
        from applications.models import Application
        try:
            application = Application.objects.select_related("job").get(pk=application_id)
        except Application.DoesNotExist:
            return False
        return application.applicant_id == user.id or application.job.recruiter_id == user.id

    @database_sync_to_async
    def _save_message(self, user, application_id, content):
        from .models import Message
        from applications.models import Application
        application = Application.objects.get(pk=application_id)
        message = Message.objects.create(application=application, sender=user, content=content)
        return {"timestamp": message.timestamp.strftime("%I:%M %p")}
