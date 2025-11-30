from django.http import JsonResponse
from django.db import connection
from django.core.cache import cache
import logging

logger = logging.getLogger(__name__)


def healthz(request):
    """Health check endpoint - verifica que la app esté viva"""
    return JsonResponse({'status': 'ok', 'service': 'microservice-backend'}, status=200)


def readyz(request):
    """Readiness check endpoint - verifica que la app esté lista (DB conectada)"""
    try:
        # Check database connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")

        # Check cache connection (Redis)
        try:
            cache.set('health_check', 'ok', 10)
            cache.get('health_check')
            cache_status = 'ok'
        except Exception as e:
            logger.warning(f"Cache health check failed: {e}")
            cache_status = 'degraded'

        return JsonResponse({
            'status': 'ready',
            'database': 'ok',
            'cache': cache_status
        }, status=200)
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        return JsonResponse({
            'status': 'not ready',
            'error': str(e)
        }, status=503)
