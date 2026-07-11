from django import forms
from .models import Certificate

INPUT = {"class": "form-control"}


class CertificateForm(forms.ModelForm):
    class Meta:
        model = Certificate
        fields = ["title", "issuing_organization", "issue_date", "file"]
        widgets = {
            "title": forms.TextInput(attrs={**INPUT, "placeholder": "e.g. AWS Certified Solutions Architect"}),
            "issuing_organization": forms.TextInput(attrs={**INPUT, "placeholder": "e.g. Amazon Web Services"}),
            "issue_date": forms.DateInput(attrs={**INPUT, "type": "date"}),
            "file": forms.ClearableFileInput(attrs={"class": "form-control", "accept": ".pdf,.jpg,.jpeg,.png"}),
        }
