"""Shared text normalization helpers for document extractors."""

import re


def normalize_text(text):
    """Collapse excessive whitespace while preserving line breaks for NER."""
    if not text:
        return ''
    lines = [re.sub(r'[ \t]+', ' ', line).strip() for line in text.splitlines()]
    cleaned = '\n'.join(line for line in lines if line)
    return re.sub(r'\n{3,}', '\n\n', cleaned).strip()
