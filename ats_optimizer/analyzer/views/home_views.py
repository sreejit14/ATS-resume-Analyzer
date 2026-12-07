"""Home landing page view."""

from django.db.models import Avg, Count
from django.shortcuts import render
from django.views import View
from ..models import JobPosting, ResumeAnalysis


class HomeView(View):
    """Render the landing page with user-scoped stats when authenticated."""

    template_name = 'analyzer/home.html'

    def get(self, request):
        if request.user.is_authenticated:
            stats = ResumeAnalysis.objects.filter(user=request.user).aggregate(
                total_analyses=Count('id'),
                avg_score=Avg('ats_score'),
            )
            total_analyses = stats['total_analyses'] or 0
            avg_ats_score = round(stats['avg_score'] or 0.0, 1)
            total_jobs = JobPosting.objects.filter(user=request.user).count()
        else:
            total_analyses = 0
            avg_ats_score = 0.0
            total_jobs = 0

        context = {
            'total_analyses': total_analyses,
            'avg_ats_score': avg_ats_score,
            'total_jobs': total_jobs,
        }
        return render(request, self.template_name, context)
