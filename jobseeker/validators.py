"""
MODULE 2: Job Seeker Dashboard — resume upload validators

Kept as standalone functions (not lambdas) so Django can serialize them
into migrations if ever attached directly to a model field.
"""

import os
from django.conf import settings
from django.core.exceptions import ValidationError


def validate_resume_extension(file):
    ext = os.path.splitext(file.name)[1].lower()
    allowed = getattr(settings, "ALLOWED_RESUME_EXTENSIONS", [".pdf", ".doc", ".docx"])
    if ext not in allowed:
        raise ValidationError(
            f"Unsupported file type '{ext}'. Allowed types: {', '.join(allowed)}"
        )


def validate_resume_size(file):
    max_mb = getattr(settings, "MAX_UPLOAD_SIZE_MB", 5)
    max_bytes = max_mb * 1024 * 1024
    if file.size > max_bytes:
        raise ValidationError(f"File too large. Maximum allowed size is {max_mb}MB.")
