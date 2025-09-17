"""
BusiMap Rwanda - Business URLs
URL patterns for business-related endpoints
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'businesses'

# API URL patterns
urlpatterns = [
    # Business endpoints
    path('', views.BusinessListView.as_view(), name='business-list'),
    path('search/', views.BusinessSearchView.as_view(), name='business-search'),
    path('nearby/', views.nearby_businesses, name='nearby-businesses'),
    path('create/', views.BusinessCreateView.as_view(), name='business-create'),
    path('categories/', views.BusinessCategoryListView.as_view(), name='category-list'),
    
    # Business detail endpoints
    path('<slug:slug>/', views.BusinessDetailView.as_view(), name='business-detail'),
    path('<slug:slug>/update/', views.BusinessUpdateView.as_view(), name='business-update'),
    path('<slug:slug>/claim/', views.claim_business, name='claim-business'),
    path('<slug:slug>/analytics/', views.business_analytics, name='business-analytics'),
    path('<slug:slug>/action/', views.increment_business_action, name='business-action'),
    
    # Review endpoints
    path('<slug:business_slug>/reviews/', views.BusinessReviewListView.as_view(), name='review-list'),
    path('<slug:business_slug>/reviews/<uuid:pk>/', views.BusinessReviewDetailView.as_view(), name='review-detail'),
    path('<slug:business_slug>/reviews/<uuid:review_id>/helpful/', views.review_helpfulness_vote, name='review-helpful'),
    path('<slug:business_slug>/reviews/<uuid:review_id>/report/', views.report_review, name='review-report'),
    path('<slug:business_slug>/reviews/<uuid:review_id>/respond/', views.respond_to_review, name='review-respond'),
]
