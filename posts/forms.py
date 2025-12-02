from django import forms
from .models import Post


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


