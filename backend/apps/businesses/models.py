"""
BusiMap Rwanda - Business Models
Professional business management with Rwanda-specific features
"""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator
from django.contrib.postgres.fields import ArrayField
from apps.common.models import (
    TimeStampedModel, LocationModel, SoftDeleteModel, RatingModel,
    SearchableModel, MetaDataModel, StatusModel, ViewCountModel,
    VerificationModel
)


class BusinessCategory(TimeStampedModel, SoftDeleteModel):
    """
    Business categories with hierarchical structure
    """
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text="Category name"
    )
    slug = models.SlugField(
        max_length=120,
        unique=True,
        help_text="URL-friendly category name"
    )
    description = models.TextField(
        blank=True,
        help_text="Category description"
    )
    icon = models.CharField(
        max_length=50,
        blank=True,
        help_text="Icon identifier for UI"
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='subcategories',
        help_text="Parent category for hierarchy"
    )
    display_order = models.PositiveIntegerField(
        default=0,
        help_text="Order for displaying categories"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether category is active"
    )
    
    # Rwanda-specific fields
    kinyarwanda_name = models.CharField(
        max_length=100,
        blank=True,
        help_text="Category name in Kinyarwanda"
    )
    french_name = models.CharField(
        max_length=100,
        blank=True,
        help_text="Category name in French"
    )
    
    class Meta:
        db_table = 'business_categories'
        verbose_name = 'Business Category'
        verbose_name_plural = 'Business Categories'
        ordering = ['display_order', 'name']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['parent', 'is_active']),
        ]
    
    def __str__(self):
        return self.name
    
    def get_full_name(self):
        """Get full category path"""
        if self.parent:
            return f"{self.parent.get_full_name()} > {self.name}"
        return self.name
    
    def get_children(self):
        """Get child categories"""
        return self.subcategories.filter(is_active=True, is_deleted=False)


class Business(
    TimeStampedModel, LocationModel, SoftDeleteModel, RatingModel,
    SearchableModel, MetaDataModel, StatusModel, ViewCountModel,
    VerificationModel
):
    """
    Main business model with comprehensive features
    """
    # Basic Information
    name = models.CharField(
        max_length=200,
        help_text="Business name"
    )
    slug = models.SlugField(
        max_length=220,
        unique=True,
        help_text="URL-friendly business name"
    )
    description = models.TextField(
        blank=True,
        help_text="Business description"
    )
    short_description = models.CharField(
        max_length=500,
        blank=True,
        help_text="Brief business description"
    )
    
    # Business Details
    category = models.ForeignKey(
        BusinessCategory,
        on_delete=models.PROTECT,
        related_name='businesses',
        help_text="Primary business category"
    )
    subcategories = models.ManyToManyField(
        BusinessCategory,
        blank=True,
        related_name='secondary_businesses',
        help_text="Additional categories"
    )
    
    # Ownership and Management
    owner = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='owned_businesses',
        help_text="Business owner"
    )
    managers = models.ManyToManyField(
        'users.User',
        blank=True,
        related_name='managed_businesses',
        help_text="Business managers"
    )
    
    # Contact Information
    phone_number = models.CharField(
        max_length=15,
        validators=[
            RegexValidator(
                regex=r'^\+250[0-9]{9}$',
                message="Phone number must be in format +250XXXXXXXXX"
            )
        ],
        blank=True,
        help_text="Primary phone number"
    )
    secondary_phone = models.CharField(
        max_length=15,
        validators=[
            RegexValidator(
                regex=r'^\+250[0-9]{9}$',
                message="Phone number must be in format +250XXXXXXXXX"
            )
        ],
        blank=True,
        help_text="Secondary phone number"
    )
    email = models.EmailField(
        blank=True,
        help_text="Business email address"
    )
    website = models.URLField(
        blank=True,
        help_text="Business website"
    )
    
    # Business Hours
    opening_hours = models.JSONField(
        default=dict,
        help_text="Business opening hours as JSON"
    )
    timezone = models.CharField(
        max_length=50,
        default='Africa/Kigali',
        help_text="Business timezone"
    )
    
    # Pricing and Services
    price_range = models.CharField(
        max_length=10,
        choices=[
            ('1', 'Budget-friendly (₦)'),
            ('2', 'Moderate (₦₦)'),
            ('3', 'Expensive (₦₦₦)'),
            ('4', 'Very Expensive (₦₦₦₦)'),
        ],
        blank=True,
        help_text="Price range indicator"
    )
    services_offered = ArrayField(
        models.CharField(max_length=100),
        blank=True,
        default=list,
        help_text="List of services offered"
    )
    payment_methods = ArrayField(
        models.CharField(max_length=50),
        blank=True,
        default=list,
        help_text="Accepted payment methods"
    )
    
    # Features and Amenities
    has_parking = models.BooleanField(default=False, help_text="Has parking available")
    has_wifi = models.BooleanField(default=False, help_text="Has WiFi available")
    is_wheelchair_accessible = models.BooleanField(default=False, help_text="Wheelchair accessible")
    has_delivery = models.BooleanField(default=False, help_text="Offers delivery service")
    accepts_credit_cards = models.BooleanField(default=False, help_text="Accepts credit cards")
    
    # Business Registration
    license_number = models.CharField(
        max_length=50,
        blank=True,
        help_text="Business license number"
    )
    tax_id = models.CharField(
        max_length=50,
        blank=True,
        help_text="Tax identification number"
    )
    registration_date = models.DateField(
        null=True,
        blank=True,
        help_text="Business registration date"
    )
    
    # Social Media
    facebook_url = models.URLField(blank=True, help_text="Facebook page URL")
    twitter_url = models.URLField(blank=True, help_text="Twitter profile URL")
    instagram_url = models.URLField(blank=True, help_text="Instagram profile URL")
    whatsapp_number = models.CharField(
        max_length=15,
        blank=True,
        help_text="WhatsApp business number"
    )
    
    # Analytics
    total_views = models.PositiveIntegerField(default=0, help_text="Total profile views")
    monthly_views = models.PositiveIntegerField(default=0, help_text="Monthly profile views")
    total_calls = models.PositiveIntegerField(default=0, help_text="Total phone calls made")
    total_directions = models.PositiveIntegerField(default=0, help_text="Total direction requests")
    
    # Language Support
    languages_spoken = ArrayField(
        models.CharField(max_length=20),
        blank=True,
        default=list,
        help_text="Languages spoken at business"
    )
    
    class Meta:
        db_table = 'businesses'
        verbose_name = 'Business'
        verbose_name_plural = 'Businesses'
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['slug']),
            models.Index(fields=['category', 'status']),
            models.Index(fields=['owner']),
            models.Index(fields=['province', 'district']),
            models.Index(fields=['latitude', 'longitude']),
            models.Index(fields=['is_verified', 'status']),
            models.Index(fields=['rating_average']),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(rating_average__gte=0.0) & models.Q(rating_average__lte=5.0),
                name='valid_rating_range'
            ),
        ]
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        """Get business detail URL"""
        return f"/businesses/{self.slug}/"
    
    def is_open_now(self):
        """Check if business is currently open"""
        from django.utils import timezone
        import json
        
        if not self.opening_hours:
            return None
        
        now = timezone.now()
        current_day = now.strftime('%A').lower()
        current_time = now.time()
        
        day_hours = self.opening_hours.get(current_day)
        if not day_hours or day_hours.get('closed', False):
            return False
        
        open_time = day_hours.get('open')
        close_time = day_hours.get('close')
        
        if open_time and close_time:
            from datetime import time
            try:
                open_time = time.fromisoformat(open_time)
                close_time = time.fromisoformat(close_time)
                return open_time <= current_time <= close_time
            except:
                return None
        
        return None
    
    def get_distance_from(self, latitude, longitude):
        """Calculate distance from given coordinates"""
        from geopy.distance import geodesic
        try:
            business_location = (self.latitude, self.longitude)
            user_location = (latitude, longitude)
            return geodesic(business_location, user_location).kilometers
        except:
            return None
    
    def increment_view_count(self):
        """Increment view counter"""
        self.total_views += 1
        self.monthly_views += 1
        self.save(update_fields=['total_views', 'monthly_views'])
    
    def increment_call_count(self):
        """Increment call counter"""
        self.total_calls += 1
        self.save(update_fields=['total_calls'])
    
    def increment_directions_count(self):
        """Increment directions counter"""
        self.total_directions += 1
        self.save(update_fields=['total_directions'])


class BusinessImage(TimeStampedModel, SoftDeleteModel):
    """
    Business images and photos
    """
    business = models.ForeignKey(
        Business,
        on_delete=models.CASCADE,
        related_name='images',
        help_text="Business this image belongs to"
    )
    image = models.ImageField(
        upload_to='business_images/',
        help_text="Business image file"
    )
    caption = models.CharField(
        max_length=200,
        blank=True,
        help_text="Image caption"
    )
    alt_text = models.CharField(
        max_length=200,
        blank=True,
        help_text="Alt text for accessibility"
    )
    is_primary = models.BooleanField(
        default=False,
        help_text="Whether this is the primary business image"
    )
    display_order = models.PositiveIntegerField(
        default=0,
        help_text="Order for displaying images"
    )
    image_type = models.CharField(
        max_length=20,
        choices=[
            ('exterior', 'Exterior'),
            ('interior', 'Interior'),
            ('product', 'Product'),
            ('menu', 'Menu'),
            ('logo', 'Logo'),
            ('staff', 'Staff'),
            ('other', 'Other'),
        ],
        default='other',
        help_text="Type of image"
    )
    
    class Meta:
        db_table = 'business_images'
        ordering = ['display_order', 'created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['business', 'is_primary'],
                condition=models.Q(is_primary=True),
                name='unique_primary_image_per_business'
            ),
        ]
    
    def __str__(self):
        return f"{self.business.name} - {self.image_type}"


class BusinessHours(TimeStampedModel):
    """
    Detailed business hours with special schedules
    """
    business = models.ForeignKey(
        Business,
        on_delete=models.CASCADE,
        related_name='detailed_hours',
        help_text="Business these hours belong to"
    )
    day_of_week = models.CharField(
        max_length=10,
        choices=[
            ('monday', 'Monday'),
            ('tuesday', 'Tuesday'),
            ('wednesday', 'Wednesday'),
            ('thursday', 'Thursday'),
            ('friday', 'Friday'),
            ('saturday', 'Saturday'),
            ('sunday', 'Sunday'),
        ],
        help_text="Day of the week"
    )
    is_closed = models.BooleanField(
        default=False,
        help_text="Whether business is closed on this day"
    )
    open_time = models.TimeField(
        null=True,
        blank=True,
        help_text="Opening time"
    )
    close_time = models.TimeField(
        null=True,
        blank=True,
        help_text="Closing time"
    )
    break_start = models.TimeField(
        null=True,
        blank=True,
        help_text="Break start time (for lunch break, etc.)"
    )
    break_end = models.TimeField(
        null=True,
        blank=True,
        help_text="Break end time"
    )
    notes = models.CharField(
        max_length=200,
        blank=True,
        help_text="Additional notes about hours"
    )
    
    class Meta:
        db_table = 'business_hours'
        unique_together = ['business', 'day_of_week']
        ordering = ['day_of_week']
    
    def __str__(self):
        return f"{self.business.name} - {self.get_day_of_week_display()}"


class BusinessSpecialHours(TimeStampedModel):
    """
    Special hours for holidays, events, etc.
    """
    business = models.ForeignKey(
        Business,
        on_delete=models.CASCADE,
        related_name='special_hours',
        help_text="Business these special hours belong to"
    )
    date = models.DateField(help_text="Special date")
    is_closed = models.BooleanField(
        default=False,
        help_text="Whether business is closed on this date"
    )
    open_time = models.TimeField(
        null=True,
        blank=True,
        help_text="Special opening time"
    )
    close_time = models.TimeField(
        null=True,
        blank=True,
        help_text="Special closing time"
    )
    reason = models.CharField(
        max_length=200,
        help_text="Reason for special hours (holiday, event, etc.)"
    )
    
    class Meta:
        db_table = 'business_special_hours'
        unique_together = ['business', 'date']
        ordering = ['date']
    
    def __str__(self):
        return f"{self.business.name} - {self.date} ({self.reason})"


class BusinessClaim(TimeStampedModel, StatusModel):
    """
    Business ownership claims for verification
    """
    business = models.ForeignKey(
        Business,
        on_delete=models.CASCADE,
        related_name='claims',
        help_text="Business being claimed"
    )
    claimant = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='business_claims',
        help_text="User claiming the business"
    )
    claim_method = models.CharField(
        max_length=20,
        choices=[
            ('phone', 'Phone Verification'),
            ('email', 'Email Verification'),
            ('document', 'Document Upload'),
            ('postal', 'Postal Verification'),
        ],
        help_text="Method used to claim business"
    )
    verification_code = models.CharField(
        max_length=10,
        blank=True,
        help_text="Verification code"
    )
    documents = models.JSONField(
        default=list,
        help_text="Uploaded verification documents"
    )
    admin_notes = models.TextField(
        blank=True,
        help_text="Admin notes about the claim"
    )
    approved_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When claim was approved"
    )
    approved_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_claims',
        help_text="Admin who approved the claim"
    )
    
    class Meta:
        db_table = 'business_claims'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Claim for {self.business.name} by {self.claimant.get_full_name()}"
