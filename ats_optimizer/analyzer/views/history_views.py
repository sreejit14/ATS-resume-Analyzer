"""User-scoped analysis history list, filter, and deletion views."""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from ..models import ResumeAnalysis


class AnalysisHistoryView(LoginRequiredMixin, View):
    """Display paginated history of the user's analyses with search and score filtering."""

    template_name = 'analyzer/history.html'
    paginate_by = 15

    def get(self, request):
        queryset = (
            ResumeAnalysis.objects.select_related('job_posting')
            .filter(user=request.user)
            .order_by('-created_at')
        )

        search_query = request.GET.get('q', '').strip()
        score_filter = request.GET.get('score', '').strip()

        if search_query:
            queryset = queryset.filter(
                Q(job_posting__title__icontains=search_query)
                | Q(job_posting__company__icontains=search_query)
                | Q(applicant_name__icontains=search_query)
            )

        if score_filter == 'high':
            queryset = queryset.filter(ats_score__gte=80)
        elif score_filter == 'medium':
            queryset = queryset.filter(ats_score__gte=60, ats_score__lt=80)
        elif score_filter == 'low':
            queryset = queryset.filter(ats_score__lt=60)

        paginator = Paginator(queryset, self.paginate_by)
        analyses = paginator.get_page(request.GET.get('page'))

        context = {
            'analyses': analyses,
            'total_analyses': queryset.count(),
            'search_query': search_query,
            'score_filter': score_filter,
        }
        return render(request, self.template_name, context)


class DeleteAnalysisView(LoginRequiredMixin, View):
    """Delete a single ResumeAnalysis (and its uploaded file) owned by the user."""

    def post(self, request, analysis_id):
        analysis = get_object_or_404(ResumeAnalysis, id=analysis_id, user=request.user)
        if analysis.resume_file:
            analysis.resume_file.delete(save=False)
        analysis.delete()

        if request.session.get('analysis_id') == analysis_id:
            del request.session['analysis_id']

        messages.success(request, 'Analysis record deleted.')
        return redirect('analyzer:history')
