"""ModelForm for creating job postings."""

from django import forms
from django.core.exceptions import ValidationError
from ..models import JobPosting
from .mixins import EXPERIENCE_LEVEL_CHOICES, JOB_TYPE_CHOICES, validate_job_description_text


class JobPostingForm(forms.ModelForm):
    """Form for creating and validating JobPosting records."""

    class Meta:
        model = JobPosting
        fields = ['title', 'company', 'description', 'location', 'experience_level', 'job_type']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter job title'}),
            'company': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Company name'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'Job description...',
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Job location (optional)',
            }),
            'experience_level': forms.Select(attrs={'class': 'form-select'}, choices=EXPERIENCE_LEVEL_CHOICES),
            'job_type': forms.Select(attrs={'class': 'form-select'}, choices=JOB_TYPE_CHOICES),
        }

    def clean_title(self):
        title = (self.cleaned_data.get('title') or '').strip()
        if len(title) < 3:
            raise ValidationError('Job title must be at least 3 characters long.')
        return title

    def clean_description(self):
        return validate_job_description_text(self.cleaned_data.get('description'))
