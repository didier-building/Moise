"""
BusiMap Rwanda - Common Views
Shared views and utilities for all apps
"""

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.http import JsonResponse
from django.views.generic import TemplateView
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


class HealthCheckView(APIView):
    """
    System health check endpoint for monitoring
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        """
        Check system health status
        """
        try:
            from django.db import connection
            from django.core.cache import cache
            
            health_data = {
                'status': 'healthy',
                'timestamp': timezone.now().isoformat(),
                'version': '1.0.0',
                'checks': {}
            }
            
            # Database health check
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT 1")
                health_data['checks']['database'] = 'healthy'
            except Exception as e:
                health_data['checks']['database'] = f'unhealthy: {str(e)}'
                health_data['status'] = 'unhealthy'
            
            # Cache health check
            try:
                cache.set('health_check', 'test', 30)
                cache_result = cache.get('health_check')
                if cache_result == 'test':
                    health_data['checks']['cache'] = 'healthy'
                else:
                    health_data['checks']['cache'] = 'unhealthy: cache test failed'
                    health_data['status'] = 'unhealthy'
            except Exception as e:
                health_data['checks']['cache'] = f'unhealthy: {str(e)}'
                health_data['status'] = 'unhealthy'
            
            # AI Service health check
            try:
                import requests
                from django.conf import settings
                
                ai_service_url = getattr(settings, 'AI_SERVICE_URL', None)
                if ai_service_url:
                    response = requests.get(f"{ai_service_url}/health/", timeout=5)
                    if response.status_code == 200:
                        health_data['checks']['ai_service'] = 'healthy'
                    else:
                        health_data['checks']['ai_service'] = f'unhealthy: status {response.status_code}'
                        health_data['status'] = 'degraded'
                else:
                    health_data['checks']['ai_service'] = 'not configured'
            except Exception as e:
                health_data['checks']['ai_service'] = f'unhealthy: {str(e)}'
                health_data['status'] = 'degraded'
            
            # Return appropriate status code
            if health_data['status'] == 'healthy':
                return Response(health_data, status=status.HTTP_200_OK)
            elif health_data['status'] == 'degraded':
                return Response(health_data, status=status.HTTP_200_OK)
            else:
                return Response(health_data, status=status.HTTP_503_SERVICE_UNAVAILABLE)
                
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return Response(
                {
                    'status': 'unhealthy',
                    'error': str(e),
                    'timestamp': timezone.now().isoformat()
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )


class HomeView(TemplateView):
    """
    Home page view with API information
    """
    template_name = 'home.html'
    
    def get(self, request, *args, **kwargs):
        """
        Return API information for home page
        """
        api_info = {
            'name': 'BusiMap Rwanda API',
            'version': '1.0.0',
            'description': 'AI-Powered Business Discovery Platform for Rwanda',
            'status': 'active',
            'timestamp': timezone.now().isoformat(),
            'endpoints': {
                'authentication': '/api/v1/auth/',
                'users': '/api/v1/users/',
                'businesses': '/api/v1/businesses/',
                'search': '/api/v1/search/',
                'locations': '/api/v1/locations/',
                'reviews': '/api/v1/reviews/',
                'analytics': '/api/v1/analytics/',
                'notifications': '/api/v1/notifications/',
            },
            'documentation': {
                'swagger': '/api/docs/',
                'redoc': '/api/redoc/',
                'schema': '/api/schema/',
            },
            'health_check': '/health/',
        }
        
        if request.content_type == 'application/json' or 'application/json' in request.META.get('HTTP_ACCEPT', ''):
            return JsonResponse(api_info)
        
        context = {'api_info': api_info}
        return self.render_to_response(context)


class BaseAPIView(APIView):
    """
    Base API view with common functionality
    """
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def log_request(self, request, response_status=None):
        """Log API request for monitoring"""
        logger.info(
            f"API Request: {request.method} {request.path} "
            f"- IP: {self.get_client_ip(request)} "
            f"- User: {getattr(request.user, 'id', 'anonymous')} "
            f"- Status: {response_status}"
        )
    
    def handle_exception(self, exc):
        """Handle exceptions with proper logging"""
        logger.error(f"API Exception: {type(exc).__name__}: {str(exc)}")
        return super().handle_exception(exc)


class PaginatedAPIView(BaseAPIView):
    """
    Base view for paginated API responses
    """
    page_size = 20
    max_page_size = 100
    
    def paginate_queryset(self, queryset, request):
        """
        Paginate queryset based on request parameters
        """
        try:
            page_size = min(
                int(request.query_params.get('page_size', self.page_size)),
                self.max_page_size
            )
            page = int(request.query_params.get('page', 1))
            
            start = (page - 1) * page_size
            end = start + page_size
            
            total_count = queryset.count()
            paginated_queryset = queryset[start:end]
            
            return {
                'results': paginated_queryset,
                'pagination': {
                    'page': page,
                    'page_size': page_size,
                    'total_count': total_count,
                    'total_pages': (total_count + page_size - 1) // page_size,
                    'has_next': end < total_count,
                    'has_previous': page > 1,
                }
            }
        except (ValueError, TypeError):
            # Invalid pagination parameters, return first page
            return {
                'results': queryset[:self.page_size],
                'pagination': {
                    'page': 1,
                    'page_size': self.page_size,
                    'total_count': queryset.count(),
                    'total_pages': (queryset.count() + self.page_size - 1) // self.page_size,
                    'has_next': queryset.count() > self.page_size,
                    'has_previous': False,
                }
            }
