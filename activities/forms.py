from django import forms
from .models import Activities

# Source / AI Citation
# Description: Figuring out how to make the checkboxes functional in adding/removing activities from favorites list
# Source: Adapted from Django Forum post "Checkbox booleanfield modelform in Django"
#   (https://forum.djangoproject.com/t/checkbox-booleanfield-modelform-in-django/6933)
# class ActivitiesForm(forms.ModelForm):
#     class Meta:
#         model = Activities
#         fields = ['favorited']
#         widgets = {
#             'favorited': forms.CheckboxInput(attrs={'class': 'form-check-input'})
#         }
        