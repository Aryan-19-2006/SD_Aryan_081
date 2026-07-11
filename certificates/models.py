"""
MODULE 9: Certificate Management — models

Table created here:
    - Certificate
"""

from django.conf import settings
from django.db import models

from .validators import validate_certificate_extension, validate_certificate_size


class Certificate(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="certificates",
        limit_choices_to={"role": "JOB_SEEKER"},
    )
    title = models.CharField(max_length=150, help_text="e.g. AWS Certified Solutions Architect")
    issuing_organization = models.CharField(max_length=150, blank=True)
    issue_date = models.DateField(null=True, blank=True)
    file = models.FileField(
        upload_to="certificates/",
        validators=[validate_certificate_extension, validate_certificate_size],
        help_text="PDF, JPG, or PNG — max 5MB.",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "certificate"
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user"])]

    def __str__(self):
        return f"{self.title} ({self.user.email})"

    @property
    def is_image(self):
        return self.file.name.lower().endswith((".jpg", ".jpeg", ".png"))
