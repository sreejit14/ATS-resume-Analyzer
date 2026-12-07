"""Boundary-safe technology and domain skill extraction."""

import re

SKILL_TERMS = (
    'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'c', 'go', 'rust',
    'ruby', 'php', 'swift', 'kotlin', 'scala', 'r', 'sql', 'nosql', 'bash',
    'html', 'css', 'sass', 'bootstrap', 'tailwind', 'react', 'angular', 'vue',
    'next.js', 'node.js', 'express', 'jquery', 'django', 'flask', 'fastapi',
    'spring boot', '.net', 'graphql', 'rest api', 'microservices',
    'postgresql', 'mysql', 'sqlite', 'mongodb', 'redis', 'elasticsearch',
    'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'ansible',
    'jenkins', 'github actions', 'ci/cd', 'linux', 'git', 'nginx', 'gunicorn',
    'machine learning', 'deep learning', 'data science', 'artificial intelligence',
    'nlp', 'computer vision', 'scikit-learn', 'pandas', 'numpy', 'scipy',
    'tensorflow', 'pytorch', 'spacy', 'power bi', 'tableau', 'excel',
    'agile', 'scrum', 'jira', 'figma', 'unit testing', 'pytest',
)

# Precompile sorted longest-first so multi-word and punctuation-heavy tokens match cleanly.
_SORTED_TERMS = sorted(SKILL_TERMS, key=len, reverse=True)
_SKILL_PATTERN = re.compile(
    r'(?<!\w)(?:' + '|'.join(re.escape(term) for term in _SORTED_TERMS) + r')(?!\w)',
    re.IGNORECASE,
)


def extract_skills(text):
    """Return a set of canonical lowercase skills found in text."""
    if not text:
        return set()
    return {match.group(0).lower() for match in _SKILL_PATTERN.finditer(text)}
