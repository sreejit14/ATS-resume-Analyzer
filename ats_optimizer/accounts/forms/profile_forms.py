"""Forms for updating user account details and ATS profile."""

from django import forms
from django.contrib.auth import get_user_model
from ..models import UserProfile

User = get_user_model()


class UserUpdateForm(forms.ModelForm):
    """Update core User identity fields."""

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email address'}),
        }


class ProfileUpdateForm(forms.ModelForm):
    """Update target job role and bio on UserProfile."""

    class Meta:
        model = UserProfile
        fields = ('target_role', 'bio')
        widgets = {
            'target_role': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Backend Python Engineer',
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Short summary of your career focus...',
            }),
        }
