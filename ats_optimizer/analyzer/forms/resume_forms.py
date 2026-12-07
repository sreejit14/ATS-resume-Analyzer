"""Standalone forms for resume upload and job description input."""

from django import forms
from .mixins import validate_job_description_text, validate_resume_file


class ResumeUploadForm(forms.Form):
    """Form for uploading resume files (.pdf, .docx, .txt)."""

    resume_file = forms.FileField(
        widget=forms.ClearableFileInput(attrs={
            'class': 'form-control',
            'accept': '.pdf,.docx,.txt',
        }),
        help_text='Upload your resume (PDF, DOCX, or TXT format, max 10MB)',
    )

    def clean_resume_file(self):
        return validate_resume_file(self.cleaned_data.get('resume_file'))


class JobDescriptionForm(forms.Form):
    """Form for standalone job description validation."""

    job_description = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 8,
            'placeholder': 'Paste the complete job description here...',
        }),
        help_text='Minimum 50 characters required',
    )

    def clean_job_description(self):
        return validate_job_description_text(self.cleaned_data.get('job_description'))
