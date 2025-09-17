"""
BusiMap Rwanda - Authentication Views
Professional JWT authentication with security features
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.contrib.auth import authenticate, logout
from django.utils import timezone
from django.core.cache import cache
from drf_spectacular.utils import extend_schema
import random
import logging

logger = logging.getLogger(__name__)


class CustomTokenObtainPairView(TokenObtainPairView):
    """
    Custom JWT token obtain view with enhanced security
    """
    
    @extend_schema(
        summary="Obtain JWT tokens",
        description="Login with email/password and get JWT access and refresh tokens",
        request={
            'type': 'object',
            'properties': {
                'email': {'type': 'string', 'format': 'email'},
                'password': {'type': 'string'},
            },
            'required': ['email', 'password']
        },
        responses={
            200: {
                'type': 'object',
                'properties': {
                    'access': {'type': 'string'},
                    'refresh': {'type': 'string'},
                    'user': {'type': 'object'},
                    'expires_in': {'type': 'integer'},
                }
            }
        },
        tags=['Authentication']
    )
    def post(self, request, *args, **kwargs):
        """Enhanced token generation with user data"""
        email = request.data.get('email')
        password = request.data.get('password')
        
        if not email or not password:
            return Response(
                {'error': 'Email and password are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Rate limiting check
        cache_key = f"login_attempts_{email}"
        attempts = cache.get(cache_key, 0)
        
        if attempts >= 5:
            return Response(
                {'error': 'Too many login attempts. Please try again later.'},
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )
        
        try:
            # Authenticate user
            user = authenticate(request, username=email, password=password)
            
            if user:
                if user.is_deleted:
                    return Response(
                        {'error': 'Account has been deactivated'},
                        status=status.HTTP_403_FORBIDDEN
                    )
                
                # Reset login attempts
                cache.delete(cache_key)
                
                # Update last activity
                user.last_activity = timezone.now()
                user.save(update_fields=['last_activity'])
                
                # Generate tokens
                refresh = RefreshToken.for_user(user)
                access_token = refresh.access_token
                
                # Add custom claims
                access_token['user_type'] = user.user_type
                access_token['is_verified'] = user.is_verified
                
                from apps.users.serializers import UserProfileSerializer
                user_data = UserProfileSerializer(user, context={'request': request}).data
                
                response_data = {
                    'access': str(access_token),
                    'refresh': str(refresh),
                    'user': user_data,
                    'expires_in': 3600,  # 1 hour
                    'token_type': 'Bearer'
                }
                
                logger.info(f"Successful login: {user.email}")
                return Response(response_data, status=status.HTTP_200_OK)
            else:
                # Increment failed attempts
                cache.set(cache_key, attempts + 1, 900)  # 15 minutes
                
                return Response(
                    {'error': 'Invalid email or password'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
                
        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            return Response(
                {'error': 'Authentication failed. Please try again.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@api_view(['POST'])
@permission_classes([AllowAny])
@extend_schema(
    summary="Request password reset",
    description="Send password reset code to user's email/phone",
    request={
        'type': 'object',
        'properties': {
            'email': {'type': 'string', 'format': 'email'},
        },
        'required': ['email']
    },
    responses={
        200: {'description': 'Password reset code sent'},
        404: {'description': 'User not found'}
    },
    tags=['Authentication']
)
def password_reset_request(request):
    """Request password reset code"""
    email = request.data.get('email')
    
    if not email:
        return Response(
            {'error': 'Email is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        from apps.users.models import User
        user = User.objects.get(email=email, is_deleted=False)
        
        # Generate reset code
        reset_code = str(random.randint(100000, 999999))
        
        # Store reset code in cache (expires in 30 minutes)
        cache_key = f"password_reset_{user.id}"
        cache.set(cache_key, reset_code, 1800)
        
        # Send reset code (implement email/SMS service)
        send_password_reset_code(user, reset_code)
        
        logger.info(f"Password reset requested for: {email}")
        return Response(
            {'message': 'Password reset code sent to your email/phone'},
            status=status.HTTP_200_OK
        )
        
    except User.DoesNotExist:
        # Don't reveal if email exists or not for security
        return Response(
            {'message': 'If an account exists, a reset code has been sent'},
            status=status.HTTP_200_OK
        )
    except Exception as e:
        logger.error(f"Password reset request error: {str(e)}")
        return Response(
            {'error': 'Failed to send reset code. Please try again.'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([AllowAny])
@extend_schema(
    summary="Reset password",
    description="Reset password using reset code",
    request={
        'type': 'object',
        'properties': {
            'email': {'type': 'string', 'format': 'email'},
            'reset_code': {'type': 'string'},
            'new_password': {'type': 'string'},
        },
        'required': ['email', 'reset_code', 'new_password']
    },
    responses={
        200: {'description': 'Password reset successful'},
        400: {'description': 'Invalid reset code or password'}
    },
    tags=['Authentication']
)
def password_reset_confirm(request):
    """Confirm password reset with code"""
    email = request.data.get('email')
    reset_code = request.data.get('reset_code')
    new_password = request.data.get('new_password')
    
    if not all([email, reset_code, new_password]):
        return Response(
            {'error': 'Email, reset code, and new password are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        from apps.users.models import User
        from django.contrib.auth.password_validation import validate_password
        from django.core.exceptions import ValidationError
        
        user = User.objects.get(email=email, is_deleted=False)
        
        # Check reset code
        cache_key = f"password_reset_{user.id}"
        stored_code = cache.get(cache_key)
        
        if not stored_code or stored_code != reset_code:
            return Response(
                {'error': 'Invalid or expired reset code'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate new password
        try:
            validate_password(new_password, user)
        except ValidationError as e:
            return Response(
                {'error': list(e.messages)},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Set new password
        user.set_password(new_password)
        user.save()
        
        # Clear reset code
        cache.delete(cache_key)
        
        logger.info(f"Password reset completed for: {email}")
        return Response(
            {'message': 'Password reset successful'},
            status=status.HTTP_200_OK
        )
        
    except User.DoesNotExist:
        return Response(
            {'error': 'Invalid reset code'},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        logger.error(f"Password reset error: {str(e)}")
        return Response(
            {'error': 'Password reset failed. Please try again.'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@extend_schema(
    summary="Logout user",
    description="Logout user and blacklist refresh token",
    request={
        'type': 'object',
        'properties': {
            'refresh_token': {'type': 'string'},
        },
        'required': ['refresh_token']
    },
    responses={
        200: {'description': 'Logout successful'},
        400: {'description': 'Invalid refresh token'}
    },
    tags=['Authentication']
)
def logout_view(request):
    """Logout user and blacklist refresh token"""
    try:
        refresh_token = request.data.get('refresh_token')
        
        if not refresh_token:
            return Response(
                {'error': 'Refresh token is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Blacklist the refresh token
        token = RefreshToken(refresh_token)
        token.blacklist()
        
        logger.info(f"User logged out: {request.user.email}")
        return Response(
            {'message': 'Logout successful'},
            status=status.HTTP_200_OK
        )
        
    except Exception as e:
        logger.error(f"Logout error: {str(e)}")
        return Response(
            {'error': 'Logout failed'},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['POST'])
@permission_classes([AllowAny])
@extend_schema(
    summary="Send verification code",
    description="Send verification code to user's phone/email",
    request={
        'type': 'object',
        'properties': {
            'phone_number': {'type': 'string'},
            'email': {'type': 'string'},
        }
    },
    responses={
        200: {'description': 'Verification code sent'},
        400: {'description': 'Invalid request'}
    },
    tags=['Authentication']
)
def send_verification_code(request):
    """Send verification code for account verification"""
    phone_number = request.data.get('phone_number')
    email = request.data.get('email')
    
    if not phone_number and not email:
        return Response(
            {'error': 'Phone number or email is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        from apps.users.models import User
        
        # Find user
        user = None
        if email:
            user = User.objects.get(email=email, is_deleted=False)
        elif phone_number:
            user = User.objects.get(phone_number=phone_number, is_deleted=False)
        
        if not user:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Generate verification code
        verification_code = str(random.randint(100000, 999999))
        user.verification_code = verification_code
        user.verification_code_expires = timezone.now() + timezone.timedelta(minutes=30)
        user.save()
        
        # Send verification code
        send_verification_code_to_user(user, verification_code)
        
        return Response(
            {'message': 'Verification code sent'},
            status=status.HTTP_200_OK
        )
        
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        logger.error(f"Send verification code error: {str(e)}")
        return Response(
            {'error': 'Failed to send verification code'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


def send_password_reset_code(user, code):
    """Send password reset code via email/SMS"""
    # Implement actual email/SMS service
    logger.info(f"Password reset code for {user.email}: {code}")


def send_verification_code_to_user(user, code):
    """Send verification code via email/SMS"""
    # Implement actual email/SMS service
    logger.info(f"Verification code for {user.phone_number}: {code}")
