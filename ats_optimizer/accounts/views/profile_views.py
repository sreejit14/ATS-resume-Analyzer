"""User profile management and personal history cleanup views."""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import Avg, Count, Max
from django.shortcuts import redirect, render
from django.views import View

from analyzer.models import JobPosting, ResumeAnalysis
from ..forms import ProfileUpdateForm, UserUpdateForm
from ..models import UserProfile


class ProfileView(LoginRequiredMixin, View):
    """Display and update the authenticated user's profile and stats."""

    template_name = 'accounts/profile.html'

    def _get_stats(self, user):
        stats = ResumeAnalysis.objects.filter(user=user).aggregate(
            total_analyses=Count('id'),
            avg_score=Avg('ats_score'),
            best_score=Max('ats_score'),
        )
        return {
            'total_analyses': stats['total_analyses'] or 0,
            'avg_ats_score': round(stats['avg_score'] or 0.0, 1),
            'best_ats_score': round(stats['best_score'] or 0.0, 1),
        }

    def get(self, request):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        context = {
            'user_form': UserUpdateForm(instance=request.user),
            'profile_form': ProfileUpdateForm(instance=profile),
            **self._get_stats(request.user),
        }
        return render(request, self.template_name, context)

    def post(self, request):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            with transaction.atomic():
                user_form.save()
                profile_form.save()
            messages.success(request, 'Your profile has been updated.')
            return redirect('accounts:profile')

        context = {
            'user_form': user_form,
            'profile_form': profile_form,
            **self._get_stats(request.user),
        }
        return render(request, self.template_name, context)


class ClearHistoryView(LoginRequiredMixin, View):
    """Delete all uploaded resumes and analysis history for the current user."""

    def post(self, request):
        user_analyses = ResumeAnalysis.objects.filter(user=request.user)
        for analysis in user_analyses:
            if analysis.resume_file:
                analysis.resume_file.delete(save=False)

        with transaction.atomic():
            deleted_count, _ = user_analyses.delete()
            JobPosting.objects.filter(user=request.user).delete()

        if 'analysis_id' in request.session:
            del request.session['analysis_id']

        messages.success(request, f'Cleared {deleted_count} resume analysis record(s) from your history.')
        return redirect('accounts:profile')
