from django import forms
from accounts.models import JobSeekerProfile
from .validators import validate_resume_extension, validate_resume_size


class ResumeUploadForm(forms.ModelForm):
    resume = forms.FileField(
        validators=[validate_resume_extension, validate_resume_size],
        widget=forms.ClearableFileInput(attrs={"class": "form-control", "accept": ".pdf,.doc,.docx"}),
        help_text="PDF, DOC, or DOCX — max 5MB.",
    )

    class Meta:
        model = JobSeekerProfile
        fields = ["resume"]
