from .models import Presignup
from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()

# https://www.appsloveworld.com/django/100/66/django-model-pre-save-validation-in-admin
class PresignupForm(forms.ModelForm):
    class Meta:
        model = Presignup
        exclude = [id, ]

    def clean_email(self):
        cd = self.cleaned_data
        email = cd['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return cd['email']