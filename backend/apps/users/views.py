"""
BusiMap Rwanda - User Views
Professional API views for user management
"""

from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.db.models import Q, Count, Avg
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiParameter
from apps.common.views import BaseAPIView, PaginatedAPIView
from apps.common.pagination import StandardPagination
from .models import User, UserLocation, UserPreferences, UserActivity
from .serializers import (
    UserRegistrationSerializer, UserProfileSerializer, UserPublicProfileSerializer,
    UserLocationSerializer, UserPreferencesSerializer, UserActivitySerializer,
    UserStatsSerializer, PasswordChangeSerializer, UserVerificationSerializer
)
import logging

logger = logging.getLogger(__name__)


class UserRegistrationView(APIView):
    """
    User registration endpoint with comprehensive validation
    """
    permission_classes = [permissions.AllowAny]
    
    @extend_schema(
        summary="Register new user",
        description="Create a new user account with email verification",
        request=UserRegistrationSerializer,
        responses={201: UserProfileSerializer},
        tags=['Authentication']
    )
    def post(self, request):
        """Register new user"""
        serializer = UserRegistrationSerializer(data=request.data)
        
        if serializer.is_valid():
            try:
                user = serializer.save()
                
                # Generate verification code
                import random
                verification_code = str(random.randint(100000, 999999))
                user.verification_code = verification_code
                user.verification_code_expires = timezone.now() + timezone.timedelta(minutes=30)
                user.save()
                
                # Send verification code (implement SMS/email service)
                self.send_verification_code(user, verification_code)
                
                # Generate JWT tokens
                refresh = RefreshToken.for_user(user)
                access_token = refresh.access_token
                
                # Prepare response
                user_serializer = UserProfileSerializer(user, context={'request': request})
                
                response_data = {
                    'user': user_serializer.data,
                    'tokens': {
                        'access': str(access_token),
                        'refresh': str(refresh),
                    },
                    'message': 'Registration successful. Please verify your phone number.',
                    'verification_required': True
                }
                
                logger.info(f"New user registered: {user.email}")
                return Response(response_data, status=status.HTTP_201_CREATED)
                
            except Exception as e:
                logger.error(f"Registration error: {str(e)}")
                return Response(
                    {'error': 'Registration failed. Please try again.'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def send_verification_code(self, user, code):
        """Send verification code via SMS or email"""
        # Implement SMS/email service integration
        # For now, just log the code
        logger.info(f"Verification code for {user.phone_number}: {code}")


class UserLoginView(APIView):
    """
    User login endpoint with JWT token generation
    """
    permission_classes = [permissions.AllowAny]
    
    @extend_schema(
        summary="User login",
        description="Authenticate user and return JWT tokens",
        request={
            'type': 'object',
            'properties': {
                'email': {'type': 'string'},
                'password': {'type': 'string'},
            },
            'required': ['email', 'password']
        },
        responses={200: UserProfileSerializer},
        tags=['Authentication']
    )
    def post(self, request):
        """Authenticate user and return tokens"""
        email = request.data.get('email')
        password = request.data.get('password')
        
        if not email or not password:
            return Response(
                {'error': 'Email and password are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Authenticate user
            user = authenticate(request, username=email, password=password)
            
            if user:
                if user.is_deleted:
                    return Response(
                        {'error': 'Account has been deactivated.'},
                        status=status.HTTP_403_FORBIDDEN
                    )
                
                # Update last activity
                user.last_activity = timezone.now()
                user.save(update_fields=['last_activity'])
                
                # Generate JWT tokens
                refresh = RefreshToken.for_user(user)
                access_token = refresh.access_token
                
                # Serialize user data
                user_serializer = UserProfileSerializer(user, context={'request': request})
                
                response_data = {
                    'user': user_serializer.data,
                    'tokens': {
                        'access': str(access_token),
                        'refresh': str(refresh),
                    },
                    'message': 'Login successful'
                }
                
                logger.info(f"User logged in: {user.email}")
                return Response(response_data, status=status.HTTP_200_OK)
            else:
                return Response(
                    {'error': 'Invalid email or password.'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
                
        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            return Response(
                {'error': 'Login failed. Please try again.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class UserProfileView(APIView):
    """
    User profile management endpoint
    """
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Get user profile",
        description="Retrieve current user's profile information",
        responses={200: UserProfileSerializer},
        tags=['Users']
    )
    def get(self, request):
        """Get current user's profile"""
        serializer = UserProfileSerializer(request.user, context={'request': request})
        return Response(serializer.data)
    
    @extend_schema(
        summary="Update user profile",
        description="Update current user's profile information",
        request=UserProfileSerializer,
        responses={200: UserProfileSerializer},
        tags=['Users']
    )
    def patch(self, request):
        """Update user profile"""
        serializer = UserProfileSerializer(
            request.user,
            data=request.data,
            partial=True,
            context={'request': request}
        )
        
        if serializer.is_valid():
            serializer.save()
            logger.info(f"Profile updated for user: {request.user.email}")
            return Response(serializer.data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserListView(generics.ListAPIView):
    """
    List all users (admin only)
    """
    serializer_class = UserPublicProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = StandardPagination
    
    def get_queryset(self):
        """Get users based on permissions"""
        if self.request.user.user_type in ['admin', 'moderator']:
            return User.objects.filter(is_deleted=False)
        else:
            # Regular users can only see public profiles
            return User.objects.filter(is_deleted=False, is_profile_public=True)
    
    @extend_schema(
        summary="List users",
        description="Get list of users (filtered based on permissions)",
        parameters=[
            OpenApiParameter('search', str, description='Search by name or email'),
            OpenApiParameter('user_type', str, description='Filter by user type'),
            OpenApiParameter('province', str, description='Filter by province'),
        ],
        responses={200: UserPublicProfileSerializer(many=True)},
        tags=['Users']
    )
    def get(self, request, *args, **kwargs):
        """List users with filtering"""
        queryset = self.get_queryset()
        
        # Apply filters
        search = request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search) |
                Q(email__icontains=search)
            )
        
        user_type = request.query_params.get('user_type')
        if user_type:
            queryset = queryset.filter(user_type=user_type)
        
        province = request.query_params.get('province')
        if province:
            queryset = queryset.filter(home_province=province)
        
        return super().get(request, *args, **kwargs)


class UserLocationListView(generics.ListCreateAPIView):
    """
    User saved locations management
    """
    serializer_class = UserLocationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Get current user's saved locations"""
        return UserLocation.objects.filter(user=self.request.user)
    
    @extend_schema(
        summary="List user locations",
        description="Get current user's saved locations",
        responses={200: UserLocationSerializer(many=True)},
        tags=['Users']
    )
    def get(self, request, *args, **kwargs):
        """List user's saved locations"""
        return super().get(request, *args, **kwargs)
    
    @extend_schema(
        summary="Add user location",
        description="Save a new location for current user",
        request=UserLocationSerializer,
        responses={201: UserLocationSerializer},
        tags=['Users']
    )
    def post(self, request, *args, **kwargs):
        """Add new saved location"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserPreferencesView(APIView):
    """
    User preferences management
    """
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Get user preferences",
        description="Retrieve current user's preferences",
        responses={200: UserPreferencesSerializer},
        tags=['Users']
    )
    def get(self, request):
        """Get user preferences"""
        preferences, created = UserPreferences.objects.get_or_create(user=request.user)
        serializer = UserPreferencesSerializer(preferences)
        return Response(serializer.data)
    
    @extend_schema(
        summary="Update user preferences",
        description="Update current user's preferences",
        request=UserPreferencesSerializer,
        responses={200: UserPreferencesSerializer},
        tags=['Users']
    )
    def patch(self, request):
        """Update user preferences"""
        preferences, created = UserPreferences.objects.get_or_create(user=request.user)
        serializer = UserPreferencesSerializer(preferences, data=request.data, partial=True)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserStatsView(APIView):
    """
    User statistics and analytics
    """
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Get user statistics",
        description="Retrieve current user's activity statistics",
        responses={200: UserStatsSerializer},
        tags=['Users']
    )
    def get(self, request):
        """Get user statistics"""
        user = request.user
        
        # Calculate statistics
        activities = UserActivity.objects.filter(user=user)
        
        stats = {
            'total_searches': activities.filter(activity_type='search').count(),
            'total_reviews': activities.filter(activity_type='review').count(),
            'total_favorites': activities.filter(activity_type='favorite').count(),
            'businesses_viewed': activities.filter(activity_type='view_business').count(),
            'avg_session_duration': 0,  # Calculate from session data
            'most_searched_category': 'restaurants',  # Calculate from search data
            'preferred_search_radius': user.preferences.default_search_radius if hasattr(user, 'preferences') else 5,
            'activity_by_day': [],  # Calculate daily activity
            'recent_activities': activities.order_by('-created_at')[:10]
        }
        
        serializer = UserStatsSerializer(stats)
        return Response(serializer.data)


class PasswordChangeView(APIView):
    """
    Password change endpoint
    """
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Change password",
        description="Change current user's password",
        request=PasswordChangeSerializer,
        responses={200: {'description': 'Password changed successfully'}},
        tags=['Authentication']
    )
    def post(self, request):
        """Change user password"""
        serializer = PasswordChangeSerializer(
            data=request.data,
            context={'request': request}
        )
        
        if serializer.is_valid():
            serializer.save()
            logger.info(f"Password changed for user: {request.user.email}")
            return Response({'message': 'Password changed successfully.'})
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserVerificationView(APIView):
    """
    User verification endpoint
    """
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Verify user account",
        description="Verify user account with verification code",
        request=UserVerificationSerializer,
        responses={200: {'description': 'Account verified successfully'}},
        tags=['Authentication']
    )
    def post(self, request):
        """Verify user account"""
        serializer = UserVerificationSerializer(
            data=request.data,
            context={'request': request}
        )
        
        if serializer.is_valid():
            serializer.save()
            logger.info(f"Account verified for user: {request.user.email}")
            return Response({'message': 'Account verified successfully.'})
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
