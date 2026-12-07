"""Keyword extraction and lemmatization using spaCy + curated skills."""

import logging
from .model_loader import get_nlp_model
from .skill_matcher import extract_skills

logger = logging.getLogger(__name__)

BOILERPLATE_LEMMAS = frozenset({
    'ability', 'applicant', 'application', 'apply', 'candidate', 'company',
    'day', 'description', 'duty', 'employee', 'employer', 'equal',
    'experience', 'help', 'ideal', 'include', 'job', 'join', 'knowledge',
    'level', 'look', 'month', 'need', 'opportunity', 'organization',
    'overview', 'people', 'person', 'position', 'preferred', 'qualification',
    'requirement', 'responsibility', 'role', 'seeker', 'skill', 'strong',
    'team', 'time', 'understanding', 'work', 'worker', 'year',
})


def extract_keywords(text, include_skills=True, doc=None):
    """Extract meaningful normalized keywords from text."""
    if not text:
        return set()

    try:
        if doc is None:
            doc = get_nlp_model()(text)

        keywords = set()
        for token in doc:
            if token.is_stop or token.is_punct or token.is_space or token.like_num:
                continue
            if token.pos_ not in ('NOUN', 'PROPN'):
                continue
            lemma = token.lemma_.strip().lower()
            if len(lemma) < 2 or lemma in BOILERPLATE_LEMMAS:
                continue
            keywords.add(lemma)

        if include_skills:
            keywords.update(extract_skills(text))

        return keywords
    except Exception as exc:
        logger.error('Keyword extraction error: %s', exc)
        return set()


def lemmatize_for_similarity(text, doc=None):
    """Return space-joined content lemmas to improve TF-IDF matching."""
    if not text:
        return ''
    try:
        if doc is None:
            doc = get_nlp_model()(text)
        tokens = [
            token.lemma_.lower()
            for token in doc
            if not (token.is_stop or token.is_punct or token.is_space)
            and len(token.lemma_.strip()) > 1
        ]
        skills = sorted(extract_skills(text))
        return ' '.join(tokens + skills)
    except Exception as exc:
        logger.error('Lemmatization error: %s', exc)
        return text.lower()
