"""
MODULE 16: Job Alerts & Notifications — delivery service

Creates the in-app Notification row and best-effort sends an email via
Django's configured EMAIL_BACKEND (console backend in dev — prints to the
terminal instead of actually sending, per settings.py). Email failures are
swallowed with a log-style print rather than raising, since a notification
email should never break the request that triggered it (e.g. a recruiter
changing an application's status shouldn't 500 because SMTP is down).
"""

from django.conf import settings
from django.core.mail import send_mail

from .models import Notification


def notify(user, notification_type, title, message, link="", send_email=True):
    notification = Notification.objects.create(
        user=user,
        notification_type=notification_type,
        title=title,
        message=message,
        link=link,
    )

    if send_email and user.email:
        try:
            send_mail(
                subject=f"careersync: {title}",
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=True,
            )
        except Exception as exc:  # pragma: no cover — never let email break the request
            print(f"[notifications] email send failed for {user.email}: {exc}")

    return notification
