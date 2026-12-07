"""Service layer for resume analysis and safe temporary file handling."""

import os
import tempfile
from .utils.resume_analyzer import ResumeAnalyzer


def create_resume_processor():
    """Return a ResumeAnalyzer instance sharing the cached NLP model."""
    return ResumeAnalyzer()


def analyze_uploaded_resume(uploaded_file, job_description):
    """Write an uploaded file to a temp path, analyze it, and always clean up."""
    ext = os.path.splitext(uploaded_file.name)[1].lower()
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp_file:
            for chunk in uploaded_file.chunks():
                tmp_file.write(chunk)
            temp_path = tmp_file.name

        analyzer = create_resume_processor()
        return analyzer.analyze_resume(temp_path, job_description)
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
        if hasattr(uploaded_file, 'seek'):
            uploaded_file.seek(0)
