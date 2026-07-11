from django import forms
from .models import CompanyReview

RATING_CHOICES = [(i, f"{i} Star{'s' if i != 1 else ''}") for i in range(5, 0, -1)]


class CompanyReviewForm(forms.ModelForm):
    rating = forms.ChoiceField(
        choices=RATING_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = CompanyReview
        fields = ["rating", "review_text"]
        widgets = {
            "review_text": forms.Textarea(attrs={
                "class": "form-control", "rows": 4,
                "placeholder": "Share your experience with this company (optional)."
            }),
        }
