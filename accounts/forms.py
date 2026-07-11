"""
MODULE 1: Authentication & User Management — forms
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.exceptions import ValidationError

from .models import User, JobSeekerProfile, RecruiterProfile


BOOTSTRAP_INPUT = {"class": "form-control"}
BOOTSTRAP_SELECT = {"class": "form-select"}


class JobSeekerRegisterForm(UserCreationForm):
    """Registration form for the Job Seeker role."""

    first_name = forms.CharField(max_length=150, widget=forms.TextInput(attrs=BOOTSTRAP_INPUT))
    last_name = forms.CharField(max_length=150, widget=forms.TextInput(attrs=BOOTSTRAP_INPUT))
    email = forms.EmailField(widget=forms.EmailInput(attrs=BOOTSTRAP_INPUT))
    phone = forms.CharField(max_length=15, required=False, widget=forms.TextInput(attrs=BOOTSTRAP_INPUT))

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "phone", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].widget.attrs.update(BOOTSTRAP_INPUT)
        self.fields["password2"].widget.attrs.update(BOOTSTRAP_INPUT)

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email=email).exists():
            raise ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.username = self.cleaned_data["email"]  # keep username unique & simple
        user.phone = self.cleaned_data.get("phone", "")
        user.role = User.Role.JOB_SEEKER
        if commit:
            user.save()
        return user


class RecruiterRegisterForm(UserCreationForm):
    """Registration form for the Recruiter role — collects basic company info too."""

    first_name = forms.CharField(max_length=150, widget=forms.TextInput(attrs=BOOTSTRAP_INPUT))
    last_name = forms.CharField(max_length=150, widget=forms.TextInput(attrs=BOOTSTRAP_INPUT))
    email = forms.EmailField(widget=forms.EmailInput(attrs=BOOTSTRAP_INPUT))
    phone = forms.CharField(max_length=15, required=False, widget=forms.TextInput(attrs=BOOTSTRAP_INPUT))
    company_name = forms.CharField(max_length=150, widget=forms.TextInput(attrs=BOOTSTRAP_INPUT))
    designation = forms.CharField(max_length=100, required=False, widget=forms.TextInput(attrs=BOOTSTRAP_INPUT))

    class Meta:
        model = User
        fields = [
            "first_name", "last_name", "email", "phone",
            "company_name", "designation", "password1", "password2",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].widget.attrs.update(BOOTSTRAP_INPUT)
        self.fields["password2"].widget.attrs.update(BOOTSTRAP_INPUT)

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email=email).exists():
            raise ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.username = self.cleaned_data["email"]
        user.phone = self.cleaned_data.get("phone", "")
        user.role = User.Role.RECRUITER
        if commit:
            user.save()
            # post_save signal already created RecruiterProfile — fill it in
            profile = user.recruiter_profile
            profile.company_name = self.cleaned_data["company_name"]
            profile.designation = self.cleaned_data.get("designation", "")
            profile.save()
        return user


class EmailLoginForm(AuthenticationForm):
    """Login form — authenticates against email instead of username."""

    username = forms.EmailField(
        label="Email", widget=forms.EmailInput(attrs={**BOOTSTRAP_INPUT, "autofocus": True})
    )
    password = forms.CharField(widget=forms.PasswordInput(attrs=BOOTSTRAP_INPUT))


class JobSeekerProfileForm(forms.ModelForm):
    class Meta:
        model = JobSeekerProfile
        fields = ["location", "skills", "education", "experience_years", "bio", "profile_picture"]
        widgets = {
            "location": forms.TextInput(attrs=BOOTSTRAP_INPUT),
            "skills": forms.TextInput(attrs={**BOOTSTRAP_INPUT, "placeholder": "Python, Django, SQL"}),
            "education": forms.Textarea(attrs={**BOOTSTRAP_INPUT, "rows": 3}),
            "experience_years": forms.NumberInput(attrs=BOOTSTRAP_INPUT),
            "bio": forms.Textarea(attrs={**BOOTSTRAP_INPUT, "rows": 3}),
            "profile_picture": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }


class RecruiterProfileForm(forms.ModelForm):
    class Meta:
        model = RecruiterProfile
        fields = [
            "company_name", "company_website", "company_description",
            "company_logo", "designation",
        ]
        widgets = {
            "company_name": forms.TextInput(attrs=BOOTSTRAP_INPUT),
            "company_website": forms.URLInput(attrs=BOOTSTRAP_INPUT),
            "company_description": forms.Textarea(attrs={**BOOTSTRAP_INPUT, "rows": 4}),
            "company_logo": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "designation": forms.TextInput(attrs=BOOTSTRAP_INPUT),
        }


class UserBasicInfoForm(forms.ModelForm):
    """Editable subset of User — name and phone (email intentionally locked)."""

    class Meta:
        model = User
        fields = ["first_name", "last_name", "phone"]
        widgets = {
            "first_name": forms.TextInput(attrs=BOOTSTRAP_INPUT),
            "last_name": forms.TextInput(attrs=BOOTSTRAP_INPUT),
            "phone": forms.TextInput(attrs=BOOTSTRAP_INPUT),
        }
