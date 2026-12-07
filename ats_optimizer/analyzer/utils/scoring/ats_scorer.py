"""ATS score calculation."""

import logging

logger = logging.getLogger(__name__)


def calculate_ats_score(matching_keywords, job_keywords, similarity_ratio):
    """Combine keyword coverage (70%) and TF-IDF similarity (30%) as a 0-100 score."""
    try:
        if not job_keywords:
            keyword_ratio = 0.0
        else:
            keyword_ratio = len(matching_keywords) / len(job_keywords)

        clamped_similarity = max(0.0, min(1.0, float(similarity_ratio)))
        score = ((keyword_ratio * 0.7) + (clamped_similarity * 0.3)) * 100.0
        return round(min(100.0, max(0.0, score)), 1)
    except Exception as exc:
        logger.error('ATS score calculation error: %s', exc)
        return 0.0
