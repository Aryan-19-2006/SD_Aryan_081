"""
MODULE 9: Certificate Management — file validators

Mirrors jobseeker/validators.py's pattern (Module 2) but allows image
formats too, since certificates are commonly scanned photos/screenshots.
"""

import os
from django.conf import settings
from django.core.exceptions import ValidationError

ALLOWED_CERTIFICATE_EXTENSIONS = [".pdf", ".jpg", ".jpeg", ".png"]


def validate_certificate_extension(file):
    ext = os.path.splitext(file.name)[1].lower()
    if ext not in ALLOWED_CERTIFICATE_EXTENSIONS:
        raise ValidationError(
            f"Unsupported file type '{ext}'. Allowed types: {', '.join(ALLOWED_CERTIFICATE_EXTENSIONS)}"
        )


def validate_certificate_size(file):
    max_mb = getattr(settings, "MAX_UPLOAD_SIZE_MB", 5)
    max_bytes = max_mb * 1024 * 1024
    if file.size > max_bytes:
        raise ValidationError(f"File too large. Maximum allowed size is {max_mb}MB.")
