from django import forms
from .models import JobAlert

INPUT = {"class": "form-control"}
SELECT = {"class": "form-select"}


class JobAlertForm(forms.ModelForm):
    class Meta:
        model = JobAlert
        fields = ["keyword", "category", "location", "job_type"]
        widgets = {
            "keyword": forms.TextInput(attrs={**INPUT, "placeholder": "e.g. Django, Backend"}),
            "category": forms.Select(attrs=SELECT),
            "location": forms.TextInput(attrs={**INPUT, "placeholder": "e.g. Lucknow, Remote"}),
            "job_type": forms.Select(attrs=SELECT),
        }

    def clean(self):
        cleaned = super().clean()
        if not any(cleaned.get(f) for f in ["keyword", "category", "location", "job_type"]):
            raise forms.ValidationError("Set at least one criterion so the alert isn't matching everything.")
        return cleaned
