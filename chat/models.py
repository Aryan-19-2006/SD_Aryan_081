"""
MODULE 14: Real-time Chat — models

Table created here:
    - Message

Design notes:
    - Chat is scoped to an Application (recruiter <-> the specific applicant
      for that specific job) rather than a generic DM system — matches the
      spec ("Recruiter <-> Applicant Chat") and gives each thread clear
      access control: only the applicant and that job's recruiter can join.
    - "Online Status" (spec feature) is handled live over the WebSocket
      connection in consumers.py, not persisted here — presence is
      inherently transient and doesn't belong in the database.
"""

from django.conf import settings
from django.db import models


class Message(models.Model):
    application = models.ForeignKey(
        "applications.Application", on_delete=models.CASCADE, related_name="chat_messages"
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_messages"
    )
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        db_table = "message"
        ordering = ["timestamp"]
        indexes = [models.Index(fields=["application", "timestamp"])]

    def __str__(self):
        return f"{self.sender.email}: {self.content[:40]}"
