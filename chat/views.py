"""
MODULE 14: Real-time Chat — HTTP views

The actual real-time messaging happens over the WebSocket (consumers.py).
These views just render the chat room page (with message history for
first paint) and a simple inbox of conversations per role.
"""

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render, get_object_or_404

from accounts.models import User
from applications.models import Application

from .models import Message


@login_required
def inbox_view(request):
    """Lists conversations the user can open — scoped by role."""
    if request.user.is_job_seeker:
        applications = Application.objects.filter(applicant=request.user)
    elif request.user.is_recruiter:
        applications = Application.objects.filter(job__recruiter=request.user)
    else:
        applications = Application.objects.none()

    applications = (
        applications.exclude(status=Application.Status.WITHDRAWN)
        .select_related("job__recruiter__recruiter_profile", "applicant")
    )

    return render(request, "chat/inbox.html", {"applications": applications})


@login_required
def chat_room_view(request, application_id):
    application = get_object_or_404(Application, pk=application_id)

    is_participant = (
        application.applicant_id == request.user.id
        or application.job.recruiter_id == request.user.id
    )
    if not is_participant:
        return HttpResponseForbidden("You don't have access to this conversation.")

    other_user = (
        application.job.recruiter if request.user.id == application.applicant_id
        else application.applicant
    )

    messages = Message.objects.filter(application=application).select_related("sender")

    return render(request, "chat/room.html", {
        "application": application,
        "other_user": other_user,
        "messages": messages,
    })
