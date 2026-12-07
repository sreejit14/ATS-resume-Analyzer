"""Lightweight TF-IDF cosine similarity for low-resource deployments."""

import logging
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)


def compute_text_similarity(text1, text2):
    """Compute TF-IDF cosine similarity in [0.0, 1.0] without heavy DL models."""
    if not text1 or not text2 or not text1.strip() or not text2.strip():
        return 0.0

    try:
        vectorizer = TfidfVectorizer(
            stop_words='english',
            ngram_range=(1, 2),
            sublinear_tf=True,
        )
        matrix = vectorizer.fit_transform([text1, text2])
        score = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
        return max(0.0, min(1.0, score))
    except ValueError:
        return 0.0
    except Exception as exc:
        logger.error('Similarity calculation error: %s', exc)
        return 0.0
