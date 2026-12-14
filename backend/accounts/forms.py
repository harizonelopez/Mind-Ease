from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import User


class CustomUserCreationForm(UserCreationForm):
    #  Custom form for creating users in django-admin, uses email instead of username
    class Meta:
        model = User
        fields = (
            "email",
            "first_name",
            "last_name",
            "role"
        )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Account with the email already exists.")
        return email


class CustomUserChangeForm(UserChangeForm):
    #  Custom form for editing existing users in django-admin
    class Meta:
        model = User
        fields = "__all__"
