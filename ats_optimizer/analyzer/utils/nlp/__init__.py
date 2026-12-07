"""Atomic NLP helper exports."""

from .entity_extractor import extract_named_entities
from .keyword_extractor import extract_keywords, lemmatize_for_similarity
from .model_loader import get_nlp_model
from .similarity import compute_text_similarity
from .skill_matcher import extract_skills

__all__ = [
    'compute_text_similarity',
    'extract_keywords',
    'extract_named_entities',
    'extract_skills',
    'get_nlp_model',
    'lemmatize_for_similarity',
]
