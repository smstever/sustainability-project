from django import forms
from .models import Post, PostFlag


class PostForm(forms.ModelForm):
    is_public = forms.BooleanField(
        required=False,
        initial=True,
        label="Make this post public",
        help_text="Public posts are visible to everyone. Uncheck to make it private."
    )

    class Meta:
        model = Post
        fields = ["title", "body", "is_public"]

class ReportForm(forms.ModelForm):
    reason = forms.CharField(
        widget=forms.Textarea(attrs={"placeholder": "Describe why you are reporting this post..."}),
        label="Reason for reporting",
        max_length=1000,
        required=True
    )

    class Meta:
        model = PostFlag
        fields = ["reason"]