"""
MODULE 9: Certificate Management — views

Covers:
    - List own certificates
    - Upload a certificate
    - Delete a certificate
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404

from accounts.models import User
from accounts.views import role_required

from .models import Certificate
from .forms import CertificateForm


@login_required
@role_required(User.Role.JOB_SEEKER)
def certificate_list_view(request):
    certificates = Certificate.objects.filter(user=request.user)
    return render(request, "certificates/certificate_list.html", {"certificates": certificates})


@login_required
@role_required(User.Role.JOB_SEEKER)
def certificate_upload_view(request):
    if request.method == "POST":
        form = CertificateForm(request.POST, request.FILES)
        if form.is_valid():
            certificate = form.save(commit=False)
            certificate.user = request.user
            certificate.save()
            messages.success(request, f'"{certificate.title}" uploaded successfully.')
            return redirect("certificates:list")
    else:
        form = CertificateForm()

    return render(request, "certificates/certificate_form.html", {"form": form})


@login_required
@role_required(User.Role.JOB_SEEKER)
def certificate_delete_view(request, pk):
    certificate = get_object_or_404(Certificate, pk=pk)
    if certificate.user_id != request.user.id:
        return HttpResponseForbidden("You don't have permission to delete this certificate.")

    if request.method == "POST":
        title = certificate.title
        certificate.file.delete(save=False)
        certificate.delete()
        messages.info(request, f'"{title}" has been deleted.')
        return redirect("certificates:list")

    return render(request, "certificates/certificate_confirm_delete.html", {"certificate": certificate})
