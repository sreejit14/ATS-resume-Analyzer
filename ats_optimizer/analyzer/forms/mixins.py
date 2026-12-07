"""Shared validation helpers and form field choices."""

import os
from django.conf import settings
from django.core.exceptions import ValidationError

ALLOWED_EXTENSIONS = tuple(
    getattr(settings, 'ALLOWED_RESUME_EXTENSIONS', ['.pdf', '.docx', '.txt'])
)
MAX_FILE_SIZE_BYTES = getattr(settings, 'MAX_RESUME_SIZE_BYTES', 10 * 1024 * 1024)

EXPERIENCE_LEVEL_CHOICES = [
    ('', 'Select experience level'),
    ('entry', 'Entry Level'),
    ('junior', 'Junior'),
    ('mid', 'Mid Level'),
    ('senior', 'Senior'),
    ('lead', 'Lead/Principal'),
]

JOB_TYPE_CHOICES = [
    ('', 'Select job type'),
    ('full-time', 'Full Time'),
    ('part-time', 'Part Time'),
    ('contract', 'Contract'),
    ('freelance', 'Freelance'),
    ('internship', 'Internship'),
]


def validate_resume_file(resume_file):
    """Validate file presence, size, supported extension (.pdf, .docx, .txt), and non-empty content."""
    if not resume_file:
        raise ValidationError('Please select a resume file to upload.')

    if resume_file.size > MAX_FILE_SIZE_BYTES:
        max_mb = MAX_FILE_SIZE_BYTES // (1024 * 1024)
        raise ValidationError(f'File size cannot exceed {max_mb}MB.')

    ext = os.path.splitext(resume_file.name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValidationError('Only PDF, DOCX, and TXT files are allowed.')

    if hasattr(resume_file, 'read'):
        current_pos = resume_file.tell() if hasattr(resume_file, 'tell') else 0
        resume_file.seek(0)
        first_bytes = resume_file.read(100)
        resume_file.seek(current_pos)
        if not first_bytes:
            raise ValidationError('The uploaded file appears to be empty.')

    return resume_file


def validate_job_description_text(job_description):
    """Ensure the job description contains enough detail for meaningful matching."""
    cleaned = (job_description or '').strip()
    if len(cleaned) < 50:
        raise ValidationError('Job description must be at least 50 characters long.')
    return cleaned
