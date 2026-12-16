from django import forms
from .models import Review, ProblemReport
from django.utils.translation import gettext_lazy as _


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["rating", "text"]
        widgets = {
           "rating": forms.HiddenInput(),
            "text": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
                "placeholder": _("Your review..."),
            }),
        }
class ProblemReportForm(forms.ModelForm):
    class Meta:
        model = ProblemReport
        fields = ["category", "title", "description"]
        widgets = {
            "category": forms.Select(attrs={
                "class": "form-select",
            }),
            "title": forms.TextInput(attrs={
                "class": "form-control",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
            }),
        }
