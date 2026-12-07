"""Atomic document text extraction registry."""

import logging
import os
from .docx_extractor import extract_docx_text
from .pdf_extractor import extract_pdf_text
from .txt_extractor import extract_txt_text

logger = logging.getLogger(__name__)

EXTRACTORS = {
    '.pdf': extract_pdf_text,
    '.docx': extract_docx_text,
    '.txt': extract_txt_text,
}


def extract_text_from_file(file_path):
    """Extract text from a supported resume file (.pdf, .docx, .txt)."""
    ext = os.path.splitext(file_path)[1].lower()
    extractor = EXTRACTORS.get(ext)
    if extractor is None:
        raise ValueError(f'Unsupported file format: {ext}')
    return extractor(file_path)


__all__ = ['EXTRACTORS', 'extract_text_from_file']
