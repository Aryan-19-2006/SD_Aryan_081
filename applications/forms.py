from django import forms
from .models import Application

INPUT = {"class": "form-control"}
SELECT = {"class": "form-select"}


class ApplyForm(forms.ModelForm):
    """Shown to a job seeker on the job detail page before applying."""

    class Meta:
        model = Application
        fields = ["cover_letter"]
        widgets = {
            "cover_letter": forms.Textarea(attrs={
                **INPUT, "rows": 5,
                "placeholder": "Tell the recruiter why you're a great fit (optional)."
            }),
        }


class ApplicationStatusForm(forms.ModelForm):
    """Used by recruiters to change an applicant's status."""

    class Meta:
        model = Application
        fields = ["status"]
        widgets = {"status": forms.Select(attrs=SELECT)}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Recruiters move applications forward — hide WITHDRAWN, that's seeker-only
        self.fields["status"].choices = [
            c for c in Application.Status.choices if c[0] != Application.Status.WITHDRAWN
        ]
