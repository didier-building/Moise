"""
BusiMap Rwanda - Custom Middleware
Production-ready middleware for security and performance
"""

import time
import logging
from django.core.cache import cache
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from django.conf import settings
import json

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware(MiddlewareMixin):
    """
    Middleware to log all API requests for monitoring and analytics
    """
    
    def process_request(self, request):
        """Log incoming request"""
        request.start_time = time.time()
        
        # Log request details
        logger.info(
            f"Request: {request.method} {request.path} "
            f"- IP: {self.get_client_ip(request)} "
            f"- User-Agent: {request.META.get('HTTP_USER_AGENT', 'Unknown')}"
        )
        
        return None
    
    def process_response(self, request, response):
        """Log response details"""
        if hasattr(request, 'start_time'):
            duration = time.time() - request.start_time
            
            logger.info(
                f"Response: {request.method} {request.path} "
                f"- Status: {response.status_code} "
                f"- Duration: {duration:.3f}s "
                f"- User: {getattr(request.user, 'id', 'anonymous')}"
            )
        
        return response
    
    def get_client_ip(self, request):
        """Extract client IP from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class RateLimitMiddleware(MiddlewareMixin):
    """
    Middleware for API rate limiting to prevent abuse
    """
    
    def process_request(self, request):
        """Check rate limits for incoming requests"""
        
        # Skip rate limiting for health checks and static files
        if request.path in ['/health/', '/admin/'] or request.path.startswith('/static/'):
            return None
        
        # Get client identifier
        client_id = self.get_client_identifier(request)
        
        # Check rate limits
        if self.is_rate_limited(client_id, request):
            return JsonResponse(
                {
                    'error': 'Rate limit exceeded',
                    'detail': 'Too many requests. Please try again later.',
                    'retry_after': 60
                },
                status=429
            )
        
        return None
    
    def get_client_identifier(self, request):
        """Get unique identifier for rate limiting"""
        if request.user.is_authenticated:
            return f"user_{request.user.id}"
        else:
            # Use IP address for anonymous users
            return f"ip_{self.get_client_ip(request)}"
    
    def get_client_ip(self, request):
        """Extract client IP from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def is_rate_limited(self, client_id, request):
        """Check if client has exceeded rate limits"""
        
        # Different limits for different endpoints
        rate_limits = {
            'search': {'requests': 100, 'window': 3600},  # 100 requests per hour
            'auth': {'requests': 20, 'window': 3600},     # 20 auth requests per hour
            'api': {'requests': 1000, 'window': 3600},    # 1000 API requests per hour
        }
        
        # Determine endpoint type
        endpoint_type = 'api'  # default
        if '/search/' in request.path:
            endpoint_type = 'search'
        elif '/auth/' in request.path:
            endpoint_type = 'auth'
        
        limits = rate_limits[endpoint_type]
        cache_key = f"rate_limit_{endpoint_type}_{client_id}"
        
        # Get current request count
        current_requests = cache.get(cache_key, 0)
        
        if current_requests >= limits['requests']:
            return True
        
        # Increment counter
        cache.set(cache_key, current_requests + 1, limits['window'])
        return False


class SecurityHeadersMiddleware(MiddlewareMixin):
    """
    Middleware to add security headers to all responses
    """
    
    def process_response(self, request, response):
        """Add security headers to response"""
        
        # Content Security Policy
        response['Content-Security-Policy'] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "font-src 'self' https:; "
            "connect-src 'self' https:; "
            "frame-ancestors 'none';"
        )
        
        # Security headers
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        response['Permissions-Policy'] = (
            "geolocation=(self), "
            "microphone=(), "
            "camera=(), "
            "payment=(), "
            "usb=()"
        )
        
        # Add CORS headers for API endpoints
        if request.path.startswith('/api/'):
            response['Access-Control-Allow-Methods'] = 'GET, POST, PUT, PATCH, DELETE, OPTIONS'
            response['Access-Control-Allow-Headers'] = (
                'Accept, Accept-Language, Content-Language, Content-Type, '
                'Authorization, X-Requested-With'
            )
            response['Access-Control-Max-Age'] = '86400'
        
        return response


class ResponseTimeMiddleware(MiddlewareMixin):
    """
    Middleware to add response time header for monitoring
    """
    
    def process_request(self, request):
        """Mark request start time"""
        request.start_time = time.time()
        return None
    
    def process_response(self, request, response):
        """Add response time header"""
        if hasattr(request, 'start_time'):
            duration = time.time() - request.start_time
            response['X-Response-Time'] = f"{duration:.3f}s"
        
        return response


class APIVersionMiddleware(MiddlewareMixin):
    """
    Middleware to handle API versioning
    """
    
    def process_request(self, request):
        """Add API version to request"""
        if request.path.startswith('/api/'):
            # Extract version from URL or header
            version = self.get_api_version(request)
            request.api_version = version
        
        return None
    
    def process_response(self, request, response):
        """Add API version to response headers"""
        if hasattr(request, 'api_version'):
            response['API-Version'] = request.api_version
        
        return response
    
    def get_api_version(self, request):
        """Extract API version from request"""
        # Check URL path first (/api/v1/, /api/v2/, etc.)
        path_parts = request.path.split('/')
        for part in path_parts:
            if part.startswith('v') and part[1:].isdigit():
                return part
        
        # Check Accept header
        accept_header = request.META.get('HTTP_ACCEPT', '')
        if 'version=' in accept_header:
            try:
                version_part = accept_header.split('version=')[1].split(',')[0]
                return f"v{version_part}"
            except:
                pass
        
        # Default to v1
        return 'v1'
