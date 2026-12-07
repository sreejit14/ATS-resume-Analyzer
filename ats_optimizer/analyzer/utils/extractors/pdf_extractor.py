"""PDF text extraction using pypdf."""

import logging
from pypdf import PdfReader
from .base import normalize_text

logger = logging.getLogger(__name__)


def extract_pdf_text(file_path):
    """Extract normalized text from a PDF file."""
    try:
        reader = PdfReader(file_path)
        pages = [page.extract_text() or '' for page in reader.pages]
        return normalize_text('\n'.join(pages))
    except Exception as exc:
        logger.error('PDF extraction error for %s: %s', file_path, exc)
        raise
