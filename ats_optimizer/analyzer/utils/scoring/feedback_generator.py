"""Actionable recommendation text generator."""


def generate_feedback(ats_score, matching_keywords, missing_keywords, similarity_ratio):
    """Build concise, actionable ATS optimization feedback."""
    feedback = []

    if ats_score < 35:
        feedback.append('Your resume needs significant tailoring to match this job description.')
    elif ats_score < 65:
        feedback.append('Your resume is moderately aligned with the job requirements.')
    else:
        feedback.append('Your resume is well-aligned with the job requirements.')

    if matching_keywords:
        feedback.append(f'Matched {len(matching_keywords)} key term(s) from the job posting.')
    else:
        feedback.append('No target keywords matched yet; mirror key terminology from the posting.')

    if missing_keywords:
        top_missing = ', '.join(missing_keywords[:5])
        feedback.append(f'Consider incorporating relevant missing terms such as: {top_missing}.')

    if similarity_ratio < 0.25:
        feedback.append('Try aligning bullet phrasing and project impact closer to the role focus.')

    return ' '.join(feedback)
