from django.urls import path
from .views import (
    AnalysisAPIView,
    AnalysisHistoryView,
    DeleteAnalysisView,
    HealthCheckView,
    HomeView,
    ResultsView,
    ResumeUploadView,
)

app_name = 'analyzer'

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('upload/', ResumeUploadView.as_view(), name='upload'),
    path('results/', ResultsView.as_view(), name='results'),
    path('results/<int:analysis_id>/', ResultsView.as_view(), name='results_detail'),
    path('history/', AnalysisHistoryView.as_view(), name='history'),
    path('history/<int:analysis_id>/delete/', DeleteAnalysisView.as_view(), name='delete_analysis'),
    path('api/analyze/', AnalysisAPIView.as_view(), name='api_analyze'),
    path('health/', HealthCheckView.as_view(), name='health'),
]
