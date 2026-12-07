from django.contrib import admin
from .models import JobPosting, ResumeAnalysis


@admin.register(JobPosting)
class JobPostingAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'user', 'location', 'experience_level', 'job_type', 'created_at')
    list_filter = ('experience_level', 'job_type', 'created_at')
    search_fields = ('title', 'company', 'location', 'user__username')


@admin.register(ResumeAnalysis)
class ResumeAnalysisAdmin(admin.ModelAdmin):
    list_display = ('job_posting', 'user', 'applicant_name', 'ats_score', 'semantic_similarity', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('job_posting__title', 'job_posting__company', 'applicant_name', 'email', 'user__username')
    readonly_fields = ('created_at',)
