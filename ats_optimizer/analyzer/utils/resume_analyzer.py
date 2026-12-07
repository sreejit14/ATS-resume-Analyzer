"""Orchestrator coordinating text extraction, NLP matching, and ATS scoring."""

import logging
from .extractors import extract_text_from_file
from .nlp import (
    compute_text_similarity,
    extract_keywords,
    extract_named_entities,
    get_nlp_model,
    lemmatize_for_similarity,
)
from .scoring import calculate_ats_score, generate_feedback

logger = logging.getLogger(__name__)


class ResumeAnalyzer:
    """Thin pipeline coordinator using shared atomic NLP and scoring helpers."""

    def analyze_resume(self, resume_file_path, job_description):
        """Extract resume text and return structured ATS analysis metrics."""
        try:
            resume_text = extract_text_from_file(resume_file_path)
            if not resume_text:
                raise ValueError('Could not extract readable text from the uploaded resume.')

            nlp = get_nlp_model()
            resume_doc = nlp(resume_text)
            job_doc = nlp(job_description)

            resume_keywords = extract_keywords(resume_text, doc=resume_doc)
            job_keywords = extract_keywords(job_description, doc=job_doc)

            matching_keywords, missing_keywords = self.match_keywords(job_keywords, resume_keywords)

            resume_lemma_text = lemmatize_for_similarity(resume_text, doc=resume_doc)
            job_lemma_text = lemmatize_for_similarity(job_description, doc=job_doc)
            similarity_ratio = compute_text_similarity(job_lemma_text, resume_lemma_text)

            ats_score = calculate_ats_score(matching_keywords, job_keywords, similarity_ratio)
            names, emails, phones = extract_named_entities(resume_text, doc=resume_doc)
            feedback = generate_feedback(
                ats_score,
                matching_keywords,
                missing_keywords,
                similarity_ratio,
            )

            return {
                'resume_text': resume_text,
                'ats_score': ats_score,
                'semantic_similarity': round(similarity_ratio * 100.0, 1),
                'matching_keywords': matching_keywords,
                'missing_keywords': missing_keywords,
                'applicant_name': names[0] if names else None,
                'email': emails[0] if emails else None,
                'phone_number': phones[0] if phones else None,
                'feedback': feedback,
                'status': 'completed',
            }
        except Exception as exc:
            logger.error('Resume analysis failed: %s', exc)
            return {
                'resume_text': '',
                'ats_score': 0.0,
                'semantic_similarity': 0.0,
                'matching_keywords': [],
                'missing_keywords': [],
                'applicant_name': None,
                'email': None,
                'phone_number': None,
                'feedback': f'Analysis failed: {exc}',
                'status': 'failed',
            }

    @staticmethod
    def match_keywords(job_keywords, resume_keywords):
        """Return deterministically sorted matching and missing keyword lists."""
        job_set = set(job_keywords)
        resume_set = set(resume_keywords)
        return sorted(job_set & resume_set), sorted(job_set - resume_set)
