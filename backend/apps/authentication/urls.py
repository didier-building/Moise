"""
BusiMap Rwanda - Authentication URLs
URL routing for authentication endpoints
"""

from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

app_name = 'authentication'

urlpatterns = [
    # JWT Token endpoints
    path('login/', views.CustomTokenObtainPairView.as_view(), name='token-obtain-pair'),
    path('refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('logout/', views.logout_view, name='logout'),
    
    # Password reset endpoints
    path('password-reset/', views.password_reset_request, name='password-reset-request'),
    path('password-reset/confirm/', views.password_reset_confirm, name='password-reset-confirm'),
    
    # Account verification
    path('send-verification/', views.send_verification_code, name='send-verification'),
]
