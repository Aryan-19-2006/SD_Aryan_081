from django import forms
from django.utils import timezone
from .models import Interview

INPUT = {"class": "form-control"}
SELECT = {"class": "form-select"}


class InterviewForm(forms.ModelForm):
    class Meta:
        model = Interview
        fields = ["scheduled_date", "scheduled_time", "meeting_link", "location", "notes"]
        widgets = {
            "scheduled_date": forms.DateInput(attrs={**INPUT, "type": "date"}),
            "scheduled_time": forms.TimeInput(attrs={**INPUT, "type": "time"}),
            "meeting_link": forms.URLInput(attrs={**INPUT, "placeholder": "https://meet.google.com/..."}),
            "location": forms.TextInput(attrs={**INPUT, "placeholder": "e.g. Office Address (for in-person)"}),
            "notes": forms.Textarea(attrs={**INPUT, "rows": 3}),
        }

    def clean_scheduled_date(self):
        date = self.cleaned_data["scheduled_date"]
        if date < timezone.localdate():
            raise forms.ValidationError("Interview date can't be in the past.")
        return date

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get("meeting_link") and not cleaned.get("location"):
            raise forms.ValidationError("Provide either a meeting link or a location.")
        return cleaned
