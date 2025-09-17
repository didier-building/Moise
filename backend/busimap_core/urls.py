"""
BusiMap Rwanda URL Configuration
Professional API routing for investor-ready deployment
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import (
    SpectacularAPIView, 
    SpectacularRedocView, 
    SpectacularSwaggerView
)
from apps.common.views import HealthCheckView, HomeView

# API v1 URL patterns
api_v1_patterns = [
    # Authentication endpoints
    path('auth/', include('apps.users.urls')),
    
    # User management endpoints
    path('users/', include('apps.users.urls')),
    
    # Business management endpoints
    path('businesses/', include('apps.businesses.urls')),
    
    # Location services endpoints
    path('locations/', include('apps.locations.urls')),
    
    # Search functionality endpoints
    path('search/', include('apps.search.urls')),
    
    # Reviews and ratings endpoints
    path('reviews/', include('apps.reviews.urls')),
    
    # Analytics endpoints
    path('analytics/', include('apps.analytics.urls')),
    
    # Notifications endpoints
    path('notifications/', include('apps.notifications.urls')),
]

# Main URL patterns
urlpatterns = [
    # Home and health endpoints
    path('', HomeView.as_view(), name='home'),
    path('health/', HealthCheckView.as_view(), name='health_check'),
    
    # Admin interface
    path('admin/', admin.site.urls),
    
    # API endpoints
    path('api/v1/', include(api_v1_patterns)),
    
    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    
    # Health check endpoints
    path('health/', include('health_check.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    
    # Debug toolbar for development
    if 'debug_toolbar' in settings.INSTALLED_APPS:
        import debug_toolbar
        urlpatterns = [
            path('__debug__/', include(debug_toolbar.urls)),
        ] + urlpatterns

# Customize admin interface
admin.site.site_header = "BusiMap Rwanda Administration"
admin.site.site_title = "BusiMap Rwanda Admin"
admin.site.index_title = "Welcome to BusiMap Rwanda Administration"
