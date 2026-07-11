from django import forms
from django.utils import timezone
from .models import Job

INPUT = {"class": "form-control"}
SELECT = {"class": "form-select"}


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            "title", "description", "requirements", "location",
            "job_type", "category", "salary_min", "salary_max", "salary_currency",
            "vacancies", "expiration_date", "is_active",
        ]
        widgets = {
            "title": forms.TextInput(attrs={**INPUT, "placeholder": "e.g. Senior Backend Engineer"}),
            "description": forms.Textarea(attrs={**INPUT, "rows": 5}),
            "requirements": forms.Textarea(attrs={
                **INPUT, "rows": 4, "placeholder": "3+ years Python\nDjango, PostgreSQL\nGood communication skills"
            }),
            "location": forms.TextInput(attrs={**INPUT, "placeholder": "e.g. Lucknow, India / Remote"}),
            "job_type": forms.Select(attrs=SELECT),
            "category": forms.Select(attrs=SELECT),
            "salary_min": forms.NumberInput(attrs=INPUT),
            "salary_max": forms.NumberInput(attrs=INPUT),
            "salary_currency": forms.TextInput(attrs={**INPUT, "style": "max-width:100px"}),
            "vacancies": forms.NumberInput(attrs=INPUT),
            "expiration_date": forms.DateInput(attrs={**INPUT, "type": "date"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def clean_expiration_date(self):
        date = self.cleaned_data["expiration_date"]
        if date < timezone.localdate():
            raise forms.ValidationError("Expiration date can't be in the past.")
        return date

    def clean(self):
        cleaned = super().clean()
        salary_min = cleaned.get("salary_min")
        salary_max = cleaned.get("salary_max")
        if salary_min and salary_max and salary_min > salary_max:
            raise forms.ValidationError("Minimum salary can't exceed maximum salary.")
        return cleaned


class JobFilterForm(forms.Form):
    """
    MODULE 4: Search & Filter — public job search form.

    A GET-based form (no submit needed to bookmark/share a filtered URL).
    All fields optional; an empty form returns the full listing.
    """

    q = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            **INPUT, "placeholder": "Job title, company, or skill (e.g. Django, React)"
        }),
    )
    location = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={**INPUT, "placeholder": "City or 'Remote'"}),
    )
    category = forms.ChoiceField(
        required=False,
        choices=[("", "All Categories")] + Job.Category.choices,
        widget=forms.Select(attrs=SELECT),
    )
    job_type = forms.ChoiceField(
        required=False,
        choices=[("", "All Job Types")] + Job.JobType.choices,
        widget=forms.Select(attrs=SELECT),
    )
    salary_min = forms.DecimalField(
        required=False, min_value=0,
        widget=forms.NumberInput(attrs={**INPUT, "placeholder": "Min salary"}),
    )
    salary_max = forms.DecimalField(
        required=False, min_value=0,
        widget=forms.NumberInput(attrs={**INPUT, "placeholder": "Max salary"}),
    )

    def clean(self):
        cleaned = super().clean()
        salary_min = cleaned.get("salary_min")
        salary_max = cleaned.get("salary_max")
        if salary_min and salary_max and salary_min > salary_max:
            self.add_error("salary_max", "Max salary should be greater than min salary.")
        return cleaned

    @property
    def has_active_filters(self):
        cleaned = getattr(self, "cleaned_data", None)
        if cleaned is None:
            # Form is unbound (fresh page load, no query string) or hasn't
            # been validated yet — fall back to raw submitted data instead
            # of crashing on a missing `cleaned_data` attribute.
            cleaned = self.data
        return any(cleaned.get(f) for f in
                    ["q", "location", "category", "job_type", "salary_min", "salary_max"])
