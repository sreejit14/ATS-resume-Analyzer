"""Single-step authenticated resume upload and analysis view."""

import logging
import os
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.shortcuts import redirect, render
from django.views import View

from ..forms import CombinedUploadForm
from ..models import JobPosting, ResumeAnalysis
from ..services import analyze_uploaded_resume

logger = logging.getLogger(__name__)


class ResumeUploadView(LoginRequiredMixin, View):
    """Handle job details + resume upload and run synchronous ATS analysis."""

    template_name = 'analyzer/upload.html'
    form_class = CombinedUploadForm

    def get(self, request):
        return render(request, self.template_name, {'form': self.form_class()})

    def post(self, request):
        form = self.form_class(request.POST, request.FILES)
        if not form.is_valid():
            return render(request, self.template_name, {'form': form})

        resume_file = form.cleaned_data['resume_file']
        job_description = form.cleaned_data['job_description']
        resume_file.name = os.path.basename(resume_file.name)

        try:
            analysis_result = analyze_uploaded_resume(resume_file, job_description)
            if analysis_result['status'] != 'completed':
                messages.error(request, analysis_result['feedback'])
                return render(request, self.template_name, {'form': form})

            with transaction.atomic():
                job_posting = JobPosting.objects.create(
                    user=request.user,
                    title=form.cleaned_data['job_title'],
                    description=job_description,
                    company=form.cleaned_data['company_name'],
                    location=form.cleaned_data.get('location', ''),
                    experience_level=form.cleaned_data.get('experience_level', ''),
                    job_type=form.cleaned_data.get('job_type', ''),
                )
                resume_analysis = ResumeAnalysis.objects.create(
                    user=request.user,
                    job_posting=job_posting,
                    resume_file=resume_file,
                    ats_score=analysis_result['ats_score'],
                    semantic_similarity=analysis_result['semantic_similarity'],
                    matching_keywords=analysis_result['matching_keywords'],
                    missing_keywords=analysis_result['missing_keywords'],
                    applicant_name=analysis_result['applicant_name'],
                    email=analysis_result['email'],
                    phone_number=analysis_result['phone_number'],
                    parsed_text=analysis_result['resume_text'],
                    status=analysis_result['status'],
                    feedback=analysis_result['feedback'],
                )

            request.session['analysis_id'] = resume_analysis.id
            messages.success(request, 'Resume analysis completed successfully!')
            return redirect('analyzer:results_detail', analysis_id=resume_analysis.id)
        except Exception as exc:
            logger.exception('Unexpected error processing resume upload: %s', exc)
            messages.error(request, f'Error processing resume: {exc}')
            return render(request, self.template_name, {'form': form})
