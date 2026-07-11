"""
MODULE 16: Job Alerts & Notifications — views

Covers:
    - Notification inbox (mark read / mark all read)
    - Job Alert management (create/list/delete)
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404

from accounts.models import User
from accounts.views import role_required

from .models import Notification, JobAlert
from .forms import JobAlertForm


@login_required
def notification_list_view(request):
    notifications = Notification.objects.filter(user=request.user)
    return render(request, "notifications/notification_list.html", {"notifications": notifications})


@login_required
def mark_read_view(request, pk):
    notification = get_object_or_404(Notification, pk=pk)
    if notification.user_id != request.user.id:
        return HttpResponseForbidden("You don't have permission to modify this notification.")
    if not notification.is_read:
        notification.is_read = True
        notification.save(update_fields=["is_read"])
    if notification.link:
        return redirect(notification.link)
    return redirect("notifications:list")


@login_required
def mark_all_read_view(request):
    if request.method == "POST":
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        messages.info(request, "All notifications marked as read.")
    return redirect("notifications:list")


# ---------------------------------------------------------------------------
# Job Alerts (job seeker only)
# ---------------------------------------------------------------------------
@login_required
@role_required(User.Role.JOB_SEEKER)
def job_alert_list_view(request):
    alerts = JobAlert.objects.filter(user=request.user)
    return render(request, "notifications/job_alert_list.html", {"alerts": alerts})


@login_required
@role_required(User.Role.JOB_SEEKER)
def job_alert_create_view(request):
    if request.method == "POST":
        form = JobAlertForm(request.POST)
        if form.is_valid():
            alert = form.save(commit=False)
            alert.user = request.user
            alert.save()
            messages.success(request, "Job alert created. We'll notify you when a matching job is posted.")
            return redirect("notifications:job_alerts")
    else:
        form = JobAlertForm()

    return render(request, "notifications/job_alert_form.html", {"form": form})


@login_required
@role_required(User.Role.JOB_SEEKER)
def job_alert_delete_view(request, pk):
    alert = get_object_or_404(JobAlert, pk=pk)
    if alert.user_id != request.user.id:
        return HttpResponseForbidden("You don't have permission to delete this alert.")

    if request.method == "POST":
        alert.delete()
        messages.info(request, "Job alert deleted.")
        return redirect("notifications:job_alerts")

    return render(request, "notifications/job_alert_confirm_delete.html", {"alert": alert})
