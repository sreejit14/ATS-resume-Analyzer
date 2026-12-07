"""DOCX text extraction including paragraphs and tables."""

import logging
from docx import Document
from .base import normalize_text

logger = logging.getLogger(__name__)


def extract_docx_text(file_path):
    """Extract normalized text from DOCX paragraphs and tables."""
    try:
        doc = Document(file_path)
        parts = [p.text for p in doc.paragraphs if p.text and p.text.strip()]

        seen_cells = set()
        for table in doc.tables:
            for row in table.rows:
                row_values = []
                for cell in row.cells:
                    cell_id = id(cell._tc)
                    if cell_id in seen_cells:
                        continue
                    seen_cells.add(cell_id)
                    text = cell.text.strip()
                    if text:
                        row_values.append(text)
                if row_values:
                    parts.append(' | '.join(row_values))

        return normalize_text('\n'.join(parts))
    except Exception as exc:
        logger.error('DOCX extraction error for %s: %s', file_path, exc)
        raise
