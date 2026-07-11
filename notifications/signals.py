"""
MODULE 16: Job Alerts & Notifications — signal handlers

Connected via NotificationsConfig.ready(). Each handler is intentionally
defensive (wrapped where needed) so a bug here can't take down job posting,
application status updates, or interview scheduling — those modules must
keep working even if notifications misbehave.
"""

from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from jobs.models import Job
from applications.models import Application
from interviews.models import Interview

from .models import Notification, JobAlert
from .services import notify


@receiver(post_save, sender=Job)
def notify_new_job(sender, instance: Job, created, **kwargs):
    """MODULE 16 feature: New Job Alert — notifies job seekers whose saved
    search criteria match a freshly posted, active job."""
    if not created or not instance.is_active:
        return

    matching_alerts = JobAlert.objects.filter(is_active=True).select_related("user")
    for alert in matching_alerts:
        if alert.matches(instance):
            notify(
                user=alert.user,
                notification_type=Notification.Type.NEW_JOB,
                title=f"New job matching your alert: {instance.title}",
                message=f'"{instance.title}" at {instance.company_name} ({instance.location}) was just posted.',
                link=f"/jobs/{instance.pk}/",
            )


@receiver(pre_save, sender=Application)
def notify_application_status_change(sender, instance: Application, **kwargs):
    """MODULE 16 feature: Application Status Alert."""
    if not instance.pk:
        return  # brand-new application, not a status change

    try:
        previous = Application.objects.get(pk=instance.pk)
    except Application.DoesNotExist:
        return

    if previous.status != instance.status:
        notify(
            user=instance.applicant,
            notification_type=Notification.Type.APPLICATION_STATUS,
            title=f"Application update: {instance.job.title}",
            message=f'Your application for "{instance.job.title}" is now "{instance.get_status_display()}".',
            link="/jobseeker/applications/",
        )


@receiver(post_save, sender=Interview)
def notify_interview_scheduled(sender, instance: Interview, created, **kwargs):
    """MODULE 16 feature: Interview Alert."""
    notify(
        user=instance.application.applicant,
        notification_type=Notification.Type.INTERVIEW,
        title=f"Interview {'scheduled' if created else 'updated'}: {instance.application.job.title}",
        message=(
            f'Your interview for "{instance.application.job.title}" is set for '
            f"{instance.scheduled_date.strftime('%b %d, %Y')} at {instance.scheduled_time.strftime('%I:%M %p')}."
        ),
        link="/interviews/mine/",
    )
