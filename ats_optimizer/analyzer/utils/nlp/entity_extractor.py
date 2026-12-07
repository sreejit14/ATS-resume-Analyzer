"""Named entity extraction for candidate contact details."""

import logging
import re
from .model_loader import get_nlp_model

logger = logging.getLogger(__name__)

EMAIL_PATTERN = re.compile(
    r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'
)
PHONE_PATTERN = re.compile(
    r'(?<!\w)(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{2,5}\)?[-.\s]?){1,3}\d{3,5}(?!\w)'
)


def extract_named_entities(text, doc=None):
    """Extract candidate names, emails, and phone numbers from resume text."""
    if not text:
        return [], [], []

    try:
        header_sample = text[:3000]
        if doc is None or len(text) > 3000:
            doc = get_nlp_model()(header_sample)

        names = []
        for ent in doc.ents:
            if ent.label_ == 'PERSON':
                cleaned = ' '.join(ent.text.split())
                if 2 <= len(cleaned) <= 60 and '@' not in cleaned:
                    names.append(cleaned)

        emails = EMAIL_PATTERN.findall(text)
        phones = [
            p.strip()
            for p in PHONE_PATTERN.findall(text)
            if 10 <= len(re.sub(r'\D', '', p)) <= 15
        ]

        return names, emails, phones
    except Exception as exc:
        logger.error('Entity extraction error: %s', exc)
        return [], [], []
