"""
BusiMap Rwanda - Common Permissions
Custom permission classes for the application
"""

from rest_framework import permissions
from django.contrib.auth import get_user_model

User = get_user_model()


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object to edit it.
    """
    
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request,
        # so we'll always allow GET, HEAD or OPTIONS requests.
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to the owner of the object.
        return obj.owner == request.user


class IsOwnerManagerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow owners or managers of an object to edit it.
    """
    
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to the owner or managers
        if hasattr(obj, 'owner') and obj.owner == request.user:
            return True
        
        if hasattr(obj, 'managers') and request.user in obj.managers.all():
            return True
        
        return False


class IsVerifiedBusiness(permissions.BasePermission):
    """
    Custom permission that only allows access to verified businesses.
    """
    
    def has_object_permission(self, request, view, obj):
        return obj.is_verified


class IsBusinessOwnerOrManager(permissions.BasePermission):
    """
    Custom permission for business-specific operations.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Get business from URL kwargs
        business_slug = view.kwargs.get('business_slug')
        if business_slug:
            from apps.businesses.models import Business
            try:
                business = Business.objects.get(slug=business_slug)
                return (business.owner == request.user or 
                       request.user in business.managers.all())
            except Business.DoesNotExist:
                return False
        
        return True


class IsReviewOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission for review operations.
    """
    
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to the review owner
        return obj.reviewer == request.user


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Custom permission that only allows admin users to make changes.
    """
    
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        
        return request.user.is_authenticated and request.user.is_staff


class IsVerifiedUserOrReadOnly(permissions.BasePermission):
    """
    Custom permission that only allows verified users to make changes.
    """
    
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        
        return (request.user.is_authenticated and 
                getattr(request.user, 'is_verified', False))


class CanManageBusiness(permissions.BasePermission):
    """
    Permission for users who can manage business operations.
    """
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Check if user is owner, manager, or admin
        if request.user.is_staff:
            return True
        
        if hasattr(obj, 'business'):
            # For objects related to business (reviews, images, etc.)
            business = obj.business
            return (business.owner == request.user or 
                   request.user in business.managers.all())
        
        # For business objects directly
        return (obj.owner == request.user or 
               request.user in obj.managers.all())


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Permission that allows access to owners or admin users.
    """
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Admin users have full access
        if request.user.is_staff:
            return True
        
        # Owner has access
        if hasattr(obj, 'owner'):
            return obj.owner == request.user
        
        # For user objects, check if it's the same user
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        return False


class CanClaimBusiness(permissions.BasePermission):
    """
    Permission for business claiming operations.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # User must be verified to claim businesses
        return getattr(request.user, 'is_verified', False)
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Business must not be already claimed and verified
        return not (obj.is_verified and obj.owner != request.user)


class CanRespondToReview(permissions.BasePermission):
    """
    Permission for responding to reviews.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Get review from URL kwargs
        review_id = view.kwargs.get('review_id')
        if review_id:
            from apps.businesses.review_models import BusinessReview
            try:
                review = BusinessReview.objects.get(id=review_id)
                business = review.business
                return (business.owner == request.user or 
                       request.user in business.managers.all())
            except BusinessReview.DoesNotExist:
                return False
        
        return True


class CanModeratePlatform(permissions.BasePermission):
    """
    Permission for platform moderation operations.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Check if user has moderation permissions
        return (request.user.is_staff or 
                getattr(request.user, 'is_moderator', False))


class IsProfileOwnerOrReadOnly(permissions.BasePermission):
    """
    Permission for user profile operations.
    """
    
    def has_object_permission(self, request, view, obj):
        # Read permissions for any request
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions only for profile owner
        return obj == request.user


class CanAccessBusinessAnalytics(permissions.BasePermission):
    """
    Permission for accessing business analytics.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Get business from URL kwargs
        business_slug = view.kwargs.get('business_slug')
        if business_slug:
            from apps.businesses.models import Business
            try:
                business = Business.objects.get(slug=business_slug)
                # Only owners, managers, and admins can access analytics
                return (request.user.is_staff or
                       business.owner == request.user or 
                       request.user in business.managers.all())
            except Business.DoesNotExist:
                return False
        
        return True


class RateLimitedPermission(permissions.BasePermission):
    """
    Permission that implements rate limiting for certain operations.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return True  # Anonymous users handled by other permissions
        
        # Implement rate limiting logic here
        # This is a placeholder - you'd implement actual rate limiting
        return True


class IsActiveUser(permissions.BasePermission):
    """
    Permission that only allows active users.
    """
    
    def has_permission(self, request, view):
        return (request.user.is_authenticated and 
                request.user.is_active and
                not getattr(request.user, 'is_suspended', False))
