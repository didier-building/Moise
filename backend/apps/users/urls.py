"""
BusiMap Rwanda - User URLs
URL routing for user management endpoints
"""

from django.urls import path, include
from . import views

app_name = 'users'

urlpatterns = [
    # Authentication endpoints
    path('register/', views.UserRegistrationView.as_view(), name='user-register'),
    path('login/', views.UserLoginView.as_view(), name='user-login'),
    
    # Profile management
    path('profile/', views.UserProfileView.as_view(), name='user-profile'),
    path('profile/password/', views.PasswordChangeView.as_view(), name='change-password'),
    path('profile/verify/', views.UserVerificationView.as_view(), name='verify-account'),
    
    # User listings and search
    path('', views.UserListView.as_view(), name='user-list'),
    
    # User locations
    path('locations/', views.UserLocationListView.as_view(), name='user-locations'),
    
    # User preferences
    path('preferences/', views.UserPreferencesView.as_view(), name='user-preferences'),
    
    # User statistics
    path('stats/', views.UserStatsView.as_view(), name='user-stats'),
]
