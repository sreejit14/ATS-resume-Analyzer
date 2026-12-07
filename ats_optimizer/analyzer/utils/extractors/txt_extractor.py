"""Plain-text file extraction with encoding fallbacks."""

import logging
from .base import normalize_text

logger = logging.getLogger(__name__)
FALLBACK_ENCODINGS = ('utf-8', 'utf-8-sig', 'cp1252', 'latin-1')


def extract_txt_text(file_path):
    """Extract normalized text from a TXT file using safe encoding fallbacks."""
    for encoding in FALLBACK_ENCODINGS:
        try:
            with open(file_path, 'r', encoding=encoding) as handle:
                return normalize_text(handle.read())
        except UnicodeDecodeError:
            continue
        except Exception as exc:
            logger.error('TXT extraction error for %s: %s', file_path, exc)
            raise

    with open(file_path, 'r', encoding='utf-8', errors='replace') as handle:
        return normalize_text(handle.read())
