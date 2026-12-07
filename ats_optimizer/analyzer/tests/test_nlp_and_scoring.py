from django.test import SimpleTestCase

from analyzer.utils.nlp import (
    compute_text_similarity,
    extract_keywords,
    extract_named_entities,
    extract_skills,
    get_nlp_model,
)
from analyzer.utils.resume_analyzer import ResumeAnalyzer
from analyzer.utils.scoring import calculate_ats_score, generate_feedback


class NLPAndScoringTests(SimpleTestCase):
    def test_nlp_model_is_cached_singleton(self):
        model_a = get_nlp_model()
        model_b = get_nlp_model()
        self.assertIs(model_a, model_b)

    def test_skill_extraction_matches_punctuation_skills(self):
        text = 'Built microservices in C++, C#, Python, and automated CI/CD with Docker.'
        skills = extract_skills(text)
        self.assertIn('c++', skills)
        self.assertIn('c#', skills)
        self.assertIn('python', skills)
        self.assertIn('ci/cd', skills)
        self.assertIn('docker', skills)

    def test_keyword_extraction_filters_boilerplate(self):
        jd = 'Ideal candidate will work in a team with strong Python, Django, and SQL skills.'
        keywords = extract_keywords(jd)
        self.assertIn('python', keywords)
        self.assertIn('django', keywords)
        self.assertIn('sql', keywords)
        self.assertNotIn('candidate', keywords)
        self.assertNotIn('team', keywords)

    def test_entity_extraction_email_and_international_phone(self):
        resume = 'Priya Nair\nEmail: priya.nair@example.com\nPhone: +91 98765 43210'
        names, emails, phones = extract_named_entities(resume)
        self.assertEqual(emails, ['priya.nair@example.com'])
        self.assertTrue(any('98765' in phone for phone in phones))
        self.assertIsInstance(names, list)

    def test_tfidf_similarity_bounds_and_empty_inputs(self):
        self.assertEqual(compute_text_similarity('', 'python developer'), 0.0)
        high = compute_text_similarity('python django postgresql api', 'python django postgresql api')
        low = compute_text_similarity('python django postgresql api', 'culinary pastry chef bakery')
        self.assertGreater(high, low)
        self.assertLessEqual(high, 1.0)
        self.assertGreaterEqual(low, 0.0)

    def test_deterministic_keyword_matching_and_scoring(self):
        matching, missing = ResumeAnalyzer.match_keywords(
            {'python', 'docker', 'sql'},
            {'sql', 'python', 'flask'},
        )
        self.assertEqual(matching, ['python', 'sql'])
        self.assertEqual(missing, ['docker'])

        score = calculate_ats_score(matching, {'python', 'docker', 'sql'}, 0.5)
        self.assertGreater(score, 0.0)
        self.assertLessEqual(score, 100.0)

        feedback = generate_feedback(score, matching, missing, 0.5)
        self.assertIn('docker', feedback)
