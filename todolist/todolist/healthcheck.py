"""
Health check views for Kubernetes liveness and readiness probes
"""
from django.http import JsonResponse
from django.db import connection
from django.core.cache import cache
import logging

logger = logging.getLogger(__name__)


def health_live(request):
    """
    Liveness probe - returns 200 if the application is running
    This checks if the service is still running
    """
    try:
        return JsonResponse({
            'status': 'alive',
            'message': 'Application is running'
        }, status=200)
    except Exception as e:
        logger.error(f"Health check (live) failed: {e}")
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=500)


def health_ready(request):
    """
    Readiness probe - returns 200 only if the application is ready to handle traffic
    This checks database connectivity, cache, and other dependencies
    """
    errors = []
    
    # Check database connectivity
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception as e:
        errors.append(f"Database: {str(e)}")
        logger.error(f"Database health check failed: {e}")
    
    # Check cache connectivity (if configured)
    try:
        cache.set('health_check', 'ok', 1)
        if cache.get('health_check') != 'ok':
            errors.append("Cache: Value not retrieved")
    except Exception as e:
        logger.warning(f"Cache health check failed: {e}")
        # Cache failure is not critical for readiness
    
    if errors:
        return JsonResponse({
            'status': 'not_ready',
            'errors': errors,
            'message': 'Application is not ready'
        }, status=503)
    
    return JsonResponse({
        'status': 'ready',
        'message': 'Application is ready'
    }, status=200)


def health_metrics(request):
    """
    Metrics endpoint for monitoring
    Returns detailed health information
    """
    try:
        # Check database
        db_status = 'ok'
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
        except Exception as e:
            db_status = f'error: {str(e)}'
        
        # Check cache
        cache_status = 'ok'
        try:
            cache.set('metric_check', 'ok', 1)
            if cache.get('metric_check') != 'ok':
                cache_status = 'error: value not retrieved'
        except Exception as e:
            cache_status = f'warning: {str(e)}'
        
        return JsonResponse({
            'status': 'ok',
            'database': db_status,
            'cache': cache_status,
            'environment': {
                'debug': False,  # Always return False in response for security
            }
        }, status=200)
    except Exception as e:
        logger.error(f"Metrics health check failed: {e}")
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=500)
