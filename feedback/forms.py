from django import forms
from .models import (
    Review,
    ProblemReport,
    Idea,
    Comment,
    ExperiencePost,
    ExperienceCategory,
)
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

class IdeaForm(forms.ModelForm):
    class Meta:
        model = Idea
        fields = ["title", "description"]
        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
            }),
        }

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["text"]
        widgets = {
            "text": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": _("Write a comment..."),
            }),
        }

class ExperiencePostForm(forms.ModelForm):
    class Meta:
        model = ExperiencePost
        fields = ["post_type", "category", "title", "text"]
        widgets = {
            "post_type": forms.Select(attrs={
                "class": "form-select",
            }),
            "category": forms.Select(attrs={
                "class": "form-select",
            }),
            "title": forms.TextInput(attrs={
                "class": "form-control",
            }),
            "text": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 8,
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].queryset = ExperienceCategory.objects.filter(
            is_active=True
        )
        self.fields["category"].required = False