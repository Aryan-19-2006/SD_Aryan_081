from django import forms
from .models import Project, ResumeBuilderProfile

INPUT = {"class": "form-control"}
SELECT = {"class": "form-select"}


class ResumeBuilderProfileForm(forms.ModelForm):
    class Meta:
        model = ResumeBuilderProfile
        fields = ["summary", "template"]
        widgets = {
            "summary": forms.Textarea(attrs={
                **INPUT, "rows": 4,
                "placeholder": "A 2-3 sentence professional summary highlighting your goals and strengths."
            }),
            "template": forms.Select(attrs=SELECT),
        }


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ["title", "description", "tech_stack", "link", "order"]
        widgets = {
            "title": forms.TextInput(attrs={**INPUT, "placeholder": "e.g. careersync Job Portal"}),
            "description": forms.Textarea(attrs={**INPUT, "rows": 3}),
            "tech_stack": forms.TextInput(attrs={**INPUT, "placeholder": "Django, Bootstrap, MySQL"}),
            "link": forms.URLInput(attrs={**INPUT, "placeholder": "https://github.com/you/project (optional)"}),
            "order": forms.NumberInput(attrs=INPUT),
        }
