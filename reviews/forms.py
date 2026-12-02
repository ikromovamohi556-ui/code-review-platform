from django import forms
from .models import ReviewComment, ReviewTask


class ReviewTaskForm(forms.ModelForm):
    class Meta:
        model = ReviewTask
        fields = [
            "title",
            "description",
            "branch_name",
            "pr_url",
            "priority",
            "status",
            "reviewer",
        ]


class ReviewCommentForm(forms.ModelForm):
    class Meta:
        model = ReviewComment
        fields = ["body"]
        widgets = {
            "body": forms.Textarea(
                attrs={"rows": 3, "placeholder": "Kod bo'yicha izoh yozing..."}
            )
        }
