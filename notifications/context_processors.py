"""
MODULE 16: Job Alerts & Notifications — context processor

Makes `unread_notifications_count` available in every template (registered
in settings.py TEMPLATES OPTIONS) so the navbar bell badge doesn't need
every view to remember to pass it in manually.
"""

def unread_notifications(request):
    if not request.user.is_authenticated:
        return {}
    from .models import Notification
    count = Notification.objects.filter(user=request.user, is_read=False).count()
    return {"unread_notifications_count": count}
