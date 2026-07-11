"""
MODULE 17: Recruiter Verification — views

Admin-only (Django's built-in `is_staff` flag, via staff_member_required)
list of recruiters with Verify / Reject / Suspend / Reinstate actions. Each
action updates RecruiterProfile.verification_status (the live state other
modules check) and appends a RecruiterVerification audit row.
"""

from django.apps import apps
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, redirect, get_object_or_404

from accounts.models import User, RecruiterProfile

from .models import RecruiterVerification

ACTION_TO_STATUS = {
    RecruiterVerification.Action.VERIFIED: RecruiterProfile.VerificationStatus.VERIFIED,
    RecruiterVerification.Action.REJECTED: RecruiterProfile.VerificationStatus.REJECTED,
    RecruiterVerification.Action.SUSPENDED: RecruiterProfile.VerificationStatus.SUSPENDED,
    RecruiterVerification.Action.REINSTATED: RecruiterProfile.VerificationStatus.PENDING,
}


def _notify_recruiter(recruiter, action, notes):
    if not apps.is_installed("notifications"):
        return
    from notifications.services import notify
    from notifications.models import Notification

    messages_by_action = {
        RecruiterVerification.Action.VERIFIED: "Your recruiter account has been verified! You can now post jobs.",
        RecruiterVerification.Action.REJECTED: "Your recruiter account verification was rejected.",
        RecruiterVerification.Action.SUSPENDED: "Your recruiter account has been suspended.",
        RecruiterVerification.Action.REINSTATED: "Your recruiter account is back under review.",
    }
    notify(
        user=recruiter,
        notification_type=Notification.Type.GENERAL,
        title="Account Verification Update",
        message=messages_by_action.get(action, "Your account status has changed.") + (f" Note: {notes}" if notes else ""),
        link="/accounts/profile/",
    )


@staff_member_required
def recruiter_verification_list_view(request):
    status_filter = request.GET.get("status", "")
    profiles = RecruiterProfile.objects.select_related("user").order_by("-created_at")
    if status_filter:
        profiles = profiles.filter(verification_status=status_filter)

    return render(request, "verification/recruiter_list.html", {
        "profiles": profiles,
        "status_filter": status_filter,
        "statuses": RecruiterProfile.VerificationStatus.choices,
    })


@staff_member_required
def recruiter_action_view(request, user_id, action):
    recruiter = get_object_or_404(User, pk=user_id, role=User.Role.RECRUITER)
    action = action.upper()

    if action not in ACTION_TO_STATUS:
        messages.error(request, "Unknown action.")
        return redirect("verification:list")

    if request.method == "POST":
        notes = request.POST.get("notes", "").strip()

        profile = recruiter.recruiter_profile
        profile.verification_status = ACTION_TO_STATUS[action]
        profile.save(update_fields=["verification_status", "updated_at"])

        RecruiterVerification.objects.create(
            recruiter=recruiter, action=action, reviewed_by=request.user, notes=notes,
        )

        _notify_recruiter(recruiter, action, notes)

        messages.success(
            request,
            f"{recruiter.recruiter_profile.company_name or recruiter.email} — status updated to {ACTION_TO_STATUS[action]}.",
        )
        return redirect("verification:list")

    return render(request, "verification/confirm_action.html", {"recruiter": recruiter, "action": action})


@staff_member_required
def recruiter_history_view(request, user_id):
    recruiter = get_object_or_404(User, pk=user_id, role=User.Role.RECRUITER)
    logs = RecruiterVerification.objects.filter(recruiter=recruiter).select_related("reviewed_by")
    return render(request, "verification/recruiter_history.html", {"recruiter": recruiter, "logs": logs})
