"""
BusiMap Rwanda - User Serializers
Professional API serializers for user management
"""

from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from .models import User, UserLocation, UserPreferences, UserActivity


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration with validation
    """
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        style={'input_type': 'password'}
    )
    password_confirm = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'}
    )
    
    class Meta:
        model = User
        fields = [
            'email', 'username', 'password', 'password_confirm',
            'first_name', 'last_name', 'phone_number',
            'user_type', 'preferred_language', 'home_province', 'home_district'
        ]
        extra_kwargs = {
            'email': {'required': True},
            'first_name': {'required': True},
            'last_name': {'required': True},
            'phone_number': {'required': True},
        }
    
    def validate(self, attrs):
        """Validate registration data"""
        password = attrs.get('password')
        password_confirm = attrs.pop('password_confirm', None)
        
        # Check password confirmation
        if password != password_confirm:
            raise serializers.ValidationError({
                'password_confirm': 'Passwords do not match.'
            })
        
        # Validate password strength
        try:
            validate_password(password)
        except ValidationError as e:
            raise serializers.ValidationError({
                'password': list(e.messages)
            })
        
        return attrs
    
    def create(self, validated_data):
        """Create new user with validated data"""
        password = validated_data.pop('password')
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        
        # Create user preferences
        UserPreferences.objects.create(user=user)
        
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for user profile information
    """
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    display_name = serializers.CharField(source='get_display_name', read_only=True)
    profile_picture_url = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'username', 'first_name', 'last_name',
            'full_name', 'display_name', 'phone_number', 'user_type',
            'preferred_language', 'profile_picture', 'profile_picture_url',
            'bio', 'date_of_birth', 'home_province', 'home_district',
            'is_profile_public', 'email_notifications', 'sms_notifications',
            'is_verified', 'last_activity', 'search_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'email', 'user_type', 'is_verified', 'last_activity',
            'search_count', 'created_at', 'updated_at'
        ]
    
    def get_profile_picture_url(self, obj):
        """Get full URL for profile picture"""
        if obj.profile_picture:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.profile_picture.url)
            return obj.profile_picture.url
        return None


class UserPublicProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for public user profile (limited information)
    """
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    profile_picture_url = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'full_name', 'profile_picture_url',
            'bio', 'home_province', 'created_at'
        ]
    
    def get_profile_picture_url(self, obj):
        """Get full URL for profile picture"""
        if obj.profile_picture and obj.is_profile_public:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.profile_picture.url)
            return obj.profile_picture.url
        return None


class UserLocationSerializer(serializers.ModelSerializer):
    """
    Serializer for user saved locations
    """
    distance_from_user = serializers.SerializerMethodField()
    
    class Meta:
        model = UserLocation
        fields = [
            'id', 'location_type', 'name', 'latitude', 'longitude',
            'address', 'province', 'district', 'sector', 'cell',
            'is_primary', 'distance_from_user', 'created_at', 'updated_at'
        ]
    
    def get_distance_from_user(self, obj):
        """Calculate distance from user's current location if available"""
        request = self.context.get('request')
        if request and hasattr(request, 'user') and request.user.is_authenticated:
            user_lat = request.META.get('HTTP_USER_LATITUDE')
            user_lng = request.META.get('HTTP_USER_LONGITUDE')
            
            if user_lat and user_lng:
                try:
                    from geopy.distance import geodesic
                    user_location = (float(user_lat), float(user_lng))
                    saved_location = (obj.latitude, obj.longitude)
                    return round(geodesic(user_location, saved_location).kilometers, 2)
                except:
                    pass
        return None


class UserPreferencesSerializer(serializers.ModelSerializer):
    """
    Serializer for user preferences
    """
    class Meta:
        model = UserPreferences
        fields = [
            'default_search_radius', 'preferred_business_categories',
            'search_filters', 'recommendation_based_on_location',
            'recommendation_based_on_history', 'recommendation_based_on_reviews',
            'share_location_data', 'share_search_history',
            'created_at', 'updated_at'
        ]


class UserActivitySerializer(serializers.ModelSerializer):
    """
    Serializer for user activity tracking
    """
    user_display_name = serializers.CharField(source='user.get_display_name', read_only=True)
    
    class Meta:
        model = UserActivity
        fields = [
            'id', 'user', 'user_display_name', 'activity_type',
            'activity_data', 'created_at'
        ]
        read_only_fields = ['id', 'user', 'created_at']


class UserStatsSerializer(serializers.Serializer):
    """
    Serializer for user statistics and analytics
    """
    total_searches = serializers.IntegerField()
    total_reviews = serializers.IntegerField()
    total_favorites = serializers.IntegerField()
    businesses_viewed = serializers.IntegerField()
    avg_session_duration = serializers.FloatField()
    most_searched_category = serializers.CharField()
    preferred_search_radius = serializers.IntegerField()
    activity_by_day = serializers.ListField()
    recent_activities = UserActivitySerializer(many=True)


class PasswordChangeSerializer(serializers.Serializer):
    """
    Serializer for password change
    """
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)
    new_password_confirm = serializers.CharField(write_only=True)
    
    def validate_old_password(self, value):
        """Validate old password"""
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError('Old password is incorrect.')
        return value
    
    def validate(self, attrs):
        """Validate new password"""
        new_password = attrs.get('new_password')
        new_password_confirm = attrs.get('new_password_confirm')
        
        if new_password != new_password_confirm:
            raise serializers.ValidationError({
                'new_password_confirm': 'New passwords do not match.'
            })
        
        # Validate password strength
        try:
            validate_password(new_password)
        except ValidationError as e:
            raise serializers.ValidationError({
                'new_password': list(e.messages)
            })
        
        return attrs
    
    def save(self):
        """Save new password"""
        password = self.validated_data['new_password']
        user = self.context['request'].user
        user.set_password(password)
        user.save()
        return user


class UserVerificationSerializer(serializers.Serializer):
    """
    Serializer for user verification process
    """
    verification_code = serializers.CharField(max_length=6, min_length=6)
    
    def validate_verification_code(self, value):
        """Validate verification code"""
        user = self.context['request'].user
        
        if not user.verification_code:
            raise serializers.ValidationError('No verification code found.')
        
        if user.verification_code != value:
            raise serializers.ValidationError('Invalid verification code.')
        
        from django.utils import timezone
        if user.verification_code_expires and user.verification_code_expires < timezone.now():
            raise serializers.ValidationError('Verification code has expired.')
        
        return value
    
    def save(self):
        """Mark user as verified"""
        user = self.context['request'].user
        user.is_verified = True
        user.verification_code = ''
        user.verification_code_expires = None
        user.save()
        return user
