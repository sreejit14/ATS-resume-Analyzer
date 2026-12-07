"""Lazy thread-safe singleton loader for the spaCy NLP model."""

import logging
import threading
import spacy

logger = logging.getLogger(__name__)

_NLP_LOCK = threading.Lock()
_NLP_MODEL = None


def get_nlp_model(model_name='en_core_web_sm'):
    """Return a cached spaCy pipeline with unused parser disabled to save RAM."""
    global _NLP_MODEL
    if _NLP_MODEL is None:
        with _NLP_LOCK:
            if _NLP_MODEL is None:
                logger.info('Loading spaCy model %s...', model_name)
                _NLP_MODEL = spacy.load(model_name, disable=['parser'])
    return _NLP_MODEL
