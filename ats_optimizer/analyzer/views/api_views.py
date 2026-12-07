"""JSON API endpoint for programmatic resume analysis."""

import logging
from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt

from ..forms import JobDescriptionForm, ResumeUploadForm
from ..services import analyze_uploaded_resume

logger = logging.getLogger(__name__)


@method_decorator(csrf_exempt, name='dispatch')
class AnalysisAPIView(View):
    """Stateless API endpoint accepting multipart resume_file + job_description."""

    def get(self, request):
        return JsonResponse({
            'message': 'ATS Resume Analyzer API',
            'endpoints': {
                'POST /api/analyze/': {
                    'content_type': 'multipart/form-data',
                    'fields': {
                        'resume_file': 'PDF, DOCX, or TXT file (max 10MB)',
                        'job_description': 'Job description text (min 50 chars)',
                    },
                },
            },
        })

    def post(self, request):
        file_form = ResumeUploadForm(request.POST, request.FILES)
        jd_form = JobDescriptionForm(request.POST)

        if not (file_form.is_valid() and jd_form.is_valid()):
            errors = {}
            errors.update(file_form.errors)
            errors.update(jd_form.errors)
            return JsonResponse({'success': False, 'errors': errors}, status=400)

        try:
            result = analyze_uploaded_resume(
                file_form.cleaned_data['resume_file'],
                jd_form.cleaned_data['job_description'],
            )
            if result['status'] != 'completed':
                return JsonResponse(
                    {'success': False, 'error': result['feedback']},
                    status=422,
                )

            return JsonResponse({
                'success': True,
                'data': {
                    'ats_score': result['ats_score'],
                    'semantic_similarity': result['semantic_similarity'],
                    'matching_keywords': result['matching_keywords'],
                    'missing_keywords': result['missing_keywords'],
                    'applicant_name': result['applicant_name'],
                    'email': result['email'],
                    'phone_number': result['phone_number'],
                    'feedback': result['feedback'],
                },
            })
        except Exception as exc:
            logger.exception('API analysis error: %s', exc)
            return JsonResponse({'success': False, 'error': 'Internal server error'}, status=500)
