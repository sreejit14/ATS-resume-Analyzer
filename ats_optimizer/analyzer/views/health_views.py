"""Lightweight health check endpoint for platform probes."""

from django.http import JsonResponse
from django.views import View


class HealthCheckView(View):
    """Return 200 OK without loading heavy NLP dependencies."""

    def get(self, request):
        return JsonResponse({'status': 'ok'})
