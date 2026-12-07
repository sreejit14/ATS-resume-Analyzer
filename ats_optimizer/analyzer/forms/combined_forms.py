"""Combined form for job details and resume upload."""

from django import forms
from django.core.exceptions import ValidationError
from .mixins import (
    EXPERIENCE_LEVEL_CHOICES,
    JOB_TYPE_CHOICES,
    validate_job_description_text,
    validate_resume_file,
)


class CombinedUploadForm(forms.Form):
    """Combined form capturing job posting metadata and resume file."""

    job_title = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter job title'}),
    )
    company_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Company name'}),
    )
    job_description = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 8,
            'placeholder': 'Paste the complete job description here...',
        }),
    )
    location = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Job location (optional)'}),
    )
    experience_level = forms.ChoiceField(
        choices=EXPERIENCE_LEVEL_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    job_type = forms.ChoiceField(
        choices=JOB_TYPE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    resume_file = forms.FileField(
        widget=forms.ClearableFileInput(attrs={
            'class': 'form-control',
            'accept': '.pdf,.docx,.txt',
        }),
    )

    def clean_job_title(self):
        title = (self.cleaned_data.get('job_title') or '').strip()
        if len(title) < 3:
            raise ValidationError('Job title must be at least 3 characters long.')
        return title

    def clean_company_name(self):
        company = (self.cleaned_data.get('company_name') or '').strip()
        if not company:
            raise ValidationError('Company name is required.')
        return company

    def clean_job_description(self):
        return validate_job_description_text(self.cleaned_data.get('job_description'))

    def clean_resume_file(self):
        return validate_resume_file(self.cleaned_data.get('resume_file'))
