"""
BusiMap Rwanda - User Models
Professional user management with Rwanda-specific features
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator
from apps.common.models import (
    TimeStampedModel, LocationModel, SoftDeleteModel, 
    MetaDataModel, StatusModel
)


class User(AbstractUser, TimeStampedModel, SoftDeleteModel, MetaDataModel):
    """
    Custom User model for BusiMap Rwanda with enhanced features
    """
    USER_TYPE_CHOICES = [
        ('customer', 'Customer'),
        ('business_owner', 'Business Owner'),
        ('admin', 'Administrator'),
        ('moderator', 'Moderator'),
    ]
    
    LANGUAGE_CHOICES = [
        ('kinyarwanda', 'Kinyarwanda'),
        ('english', 'English'),
        ('french', 'French'),
    ]
    
    # Basic Information
    email = models.EmailField(unique=True, help_text="User's email address")
    phone_number = models.CharField(
        max_length=15,
        validators=[
            RegexValidator(
                regex=r'^\+250[0-9]{9}$',
                message="Phone number must be in format +250XXXXXXXXX"
            )
        ],
        unique=True,
        help_text="Rwanda phone number (+250XXXXXXXXX)"
    )
    
    # User Type and Preferences
    user_type = models.CharField(
        max_length=20,
        choices=USER_TYPE_CHOICES,
        default='customer',
        help_text="Type of user account"
    )
    preferred_language = models.CharField(
        max_length=20,
        choices=LANGUAGE_CHOICES,
        default='kinyarwanda',
        help_text="User's preferred language"
    )
    
    # Profile Information
    profile_picture = models.ImageField(
        upload_to='user_profiles/',
        blank=True,
        null=True,
        help_text="User's profile picture"
    )
    bio = models.TextField(
        blank=True,
        max_length=500,
        help_text="User's biography"
    )
    date_of_birth = models.DateField(
        blank=True,
        null=True,
        help_text="User's date of birth"
    )
    
    # Location Preferences
    home_province = models.CharField(
        max_length=50,
        choices=[
            ('kigali', 'Kigali City'),
            ('eastern', 'Eastern Province'),
            ('northern', 'Northern Province'),
            ('southern', 'Southern Province'),
            ('western', 'Western Province'),
        ],
        blank=True,
        help_text="User's home province"
    )
    home_district = models.CharField(
        max_length=50,
        blank=True,
        help_text="User's home district"
    )
    
    # Privacy and Notifications
    is_profile_public = models.BooleanField(
        default=True,
        help_text="Whether profile is visible to other users"
    )
    email_notifications = models.BooleanField(
        default=True,
        help_text="Receive email notifications"
    )
    sms_notifications = models.BooleanField(
        default=False,
        help_text="Receive SMS notifications"
    )
    
    # Account Status
    is_verified = models.BooleanField(
        default=False,
        help_text="Whether user's phone/email is verified"
    )
    verification_code = models.CharField(
        max_length=6,
        blank=True,
        help_text="Current verification code"
    )
    verification_code_expires = models.DateTimeField(
        blank=True,
        null=True,
        help_text="When verification code expires"
    )
    
    # Activity Tracking
    last_activity = models.DateTimeField(
        auto_now=True,
        help_text="Last time user was active"
    )
    search_count = models.PositiveIntegerField(
        default=0,
        help_text="Total number of searches performed"
    )
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'phone_number', 'first_name', 'last_name']
    
    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['phone_number']),
            models.Index(fields=['user_type']),
            models.Index(fields=['home_province', 'home_district']),
        ]
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"
    
    def get_full_name(self):
        """Return user's full name"""
        return f"{self.first_name} {self.last_name}".strip()
    
    def get_display_name(self):
        """Return name for display purposes"""
        full_name = self.get_full_name()
        return full_name if full_name else self.username
    
    def can_manage_business(self, business):
        """Check if user can manage a specific business"""
        if self.user_type == 'admin':
            return True
        if self.user_type == 'business_owner':
            return business.owner == self or business.managers.filter(id=self.id).exists()
        return False
    
    def increment_search_count(self):
        """Increment user's search counter"""
        self.search_count += 1
        self.save(update_fields=['search_count'])


class UserLocation(TimeStampedModel, LocationModel):
    """
    User's saved locations (home, work, favorites)
    """
    LOCATION_TYPE_CHOICES = [
        ('home', 'Home'),
        ('work', 'Work'),
        ('favorite', 'Favorite Place'),
        ('recent', 'Recent Location'),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='saved_locations',
        help_text="User who saved this location"
    )
    location_type = models.CharField(
        max_length=20,
        choices=LOCATION_TYPE_CHOICES,
        help_text="Type of saved location"
    )
    name = models.CharField(
        max_length=100,
        help_text="Custom name for this location"
    )
    is_primary = models.BooleanField(
        default=False,
        help_text="Whether this is the primary location for this type"
    )
    
    class Meta:
        db_table = 'user_locations'
        unique_together = ['user', 'location_type', 'is_primary']
        indexes = [
            models.Index(fields=['user', 'location_type']),
            models.Index(fields=['latitude', 'longitude']),
        ]
    
    def __str__(self):
        return f"{self.user.get_display_name()} - {self.name} ({self.location_type})"


class UserPreferences(TimeStampedModel):
    """
    User's search and recommendation preferences
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='preferences',
        help_text="User these preferences belong to"
    )
    
    # Search Preferences
    default_search_radius = models.PositiveIntegerField(
        default=5,
        help_text="Default search radius in kilometers"
    )
    preferred_business_categories = models.JSONField(
        default=list,
        help_text="List of preferred business category IDs"
    )
    search_filters = models.JSONField(
        default=dict,
        help_text="Default search filters as JSON"
    )
    
    # Recommendation Preferences
    recommendation_based_on_location = models.BooleanField(
        default=True,
        help_text="Use location for recommendations"
    )
    recommendation_based_on_history = models.BooleanField(
        default=True,
        help_text="Use search history for recommendations"
    )
    recommendation_based_on_reviews = models.BooleanField(
        default=True,
        help_text="Use review history for recommendations"
    )
    
    # Privacy Preferences
    share_location_data = models.BooleanField(
        default=True,
        help_text="Share location data for better recommendations"
    )
    share_search_history = models.BooleanField(
        default=False,
        help_text="Share search history for analytics"
    )
    
    class Meta:
        db_table = 'user_preferences'
    
    def __str__(self):
        return f"Preferences for {self.user.get_display_name()}"


class UserActivity(TimeStampedModel):
    """
    Track user activities for analytics and recommendations
    """
    ACTIVITY_TYPE_CHOICES = [
        ('search', 'Search'),
        ('view_business', 'View Business'),
        ('review', 'Write Review'),
        ('favorite', 'Add Favorite'),
        ('share', 'Share Business'),
        ('call', 'Call Business'),
        ('visit_website', 'Visit Website'),
        ('get_directions', 'Get Directions'),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='activities',
        help_text="User who performed the activity"
    )
    activity_type = models.CharField(
        max_length=20,
        choices=ACTIVITY_TYPE_CHOICES,
        help_text="Type of activity"
    )
    activity_data = models.JSONField(
        default=dict,
        help_text="Activity details as JSON"
    )
    ip_address = models.GenericIPAddressField(
        blank=True,
        null=True,
        help_text="IP address when activity occurred"
    )
    user_agent = models.TextField(
        blank=True,
        help_text="User agent string"
    )
    
    class Meta:
        db_table = 'user_activities'
        indexes = [
            models.Index(fields=['user', 'activity_type']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.get_display_name()} - {self.activity_type} ({self.created_at})"


class UserSession(TimeStampedModel):
    """
    Track user sessions for analytics and security
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sessions',
        help_text="User for this session"
    )
    session_key = models.CharField(
        max_length=40,
        unique=True,
        help_text="Django session key"
    )
    ip_address = models.GenericIPAddressField(
        help_text="IP address for this session"
    )
    user_agent = models.TextField(
        help_text="User agent string"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether session is currently active"
    )
    last_activity = models.DateTimeField(
        auto_now=True,
        help_text="Last activity in this session"
    )
    location_data = models.JSONField(
        default=dict,
        blank=True,
        help_text="Location data for this session"
    )
    
    class Meta:
        db_table = 'user_sessions'
        indexes = [
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['session_key']),
            models.Index(fields=['last_activity']),
        ]
    
    def __str__(self):
        return f"Session for {self.user.get_display_name()} ({self.ip_address})"
