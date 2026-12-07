"""User-scoped results display view."""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.views import View
from ..models import ResumeAnalysis


class ResultsView(LoginRequiredMixin, View):
    """Display ATS analysis scores, keywords, candidate details, and feedback."""

    template_name = 'analyzer/results.html'

    def get(self, request, analysis_id=None):
        target_id = analysis_id or request.session.get('analysis_id')
        if not target_id:
            messages.error(request, 'No analysis results found. Please upload a resume first.')
            return redirect('analyzer:upload')

        try:
            analysis = ResumeAnalysis.objects.select_related('job_posting').get(
                id=target_id,
                user=request.user,
            )
        except ResumeAnalysis.DoesNotExist:
            messages.error(request, 'Requested analysis result could not be found.')
            return redirect('analyzer:upload')

        context = {
            'analysis': analysis,
            'job_posting': analysis.job_posting,
            'matching_count': len(analysis.matching_keywords or []),
            'missing_count': len(analysis.missing_keywords or []),
            'score_class': self._get_score_class(analysis.ats_score),
            'similarity_class': self._get_score_class(analysis.semantic_similarity),
        }
        return render(request, self.template_name, context)

    @staticmethod
    def _get_score_class(score):
        if score >= 80:
            return 'success'
        if score >= 60:
            return 'warning'
        return 'danger'
