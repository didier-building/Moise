"""
BusiMap Rwanda - Common Models
Shared database models and utilities
"""

import uuid
from django.db import models
from django.utils import timezone
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator


class TimeStampedModel(models.Model):
    """
    Abstract base model that provides self-updating 
    'created_at' and 'updated_at' fields
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True


class SoftDeleteModel(models.Model):
    """
    Abstract model that provides soft delete functionality
    """
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        abstract = True
    
    def soft_delete(self):
        """Soft delete the instance"""
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save()
    
    def restore(self):
        """Restore soft deleted instance"""
        self.is_deleted = False
        self.deleted_at = None
        self.save()


class LocationModel(models.Model):
    """
    Abstract model for location-based entities
    """
    latitude = models.FloatField(
        validators=[
            MinValueValidator(-90.0),
            MaxValueValidator(90.0)
        ],
        help_text="Latitude coordinate"
    )
    longitude = models.FloatField(
        validators=[
            MinValueValidator(-180.0),
            MaxValueValidator(180.0)
        ],
        help_text="Longitude coordinate"
    )
    address = models.TextField(blank=True, help_text="Street address")
    
    # Rwanda administrative divisions
    province = models.CharField(
        max_length=50,
        choices=[
            ('kigali', 'Kigali City'),
            ('eastern', 'Eastern Province'),
            ('northern', 'Northern Province'),
            ('southern', 'Southern Province'),
            ('western', 'Western Province'),
        ],
        help_text="Rwanda Province"
    )
    district = models.CharField(max_length=50, help_text="District name")
    sector = models.CharField(max_length=50, blank=True, help_text="Sector name")
    cell = models.CharField(max_length=50, blank=True, help_text="Cell name")
    
    class Meta:
        abstract = True


class RatingModel(models.Model):
    """
    Abstract model for entities that can be rated
    """
    rating_average = models.FloatField(
        default=0.0,
        validators=[
            MinValueValidator(0.0),
            MaxValueValidator(5.0)
        ],
        help_text="Average rating (0-5 stars)"
    )
    rating_count = models.PositiveIntegerField(
        default=0,
        help_text="Total number of ratings"
    )
    
    class Meta:
        abstract = True
    
    def update_rating(self):
        """
        Update average rating based on related reviews
        Should be implemented in child models
        """
        pass


class SearchableModel(models.Model):
    """
    Abstract model for entities that can be searched
    """
    search_keywords = models.TextField(
        blank=True,
        help_text="Keywords for search optimization"
    )
    is_searchable = models.BooleanField(
        default=True,
        help_text="Whether this item appears in search results"
    )
    
    class Meta:
        abstract = True


class MetaDataModel(models.Model):
    """
    Abstract model for storing additional metadata
    """
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional metadata as JSON"
    )
    
    class Meta:
        abstract = True


class LanguageModel(models.Model):
    """
    Abstract model for multilingual content
    """
    LANGUAGE_CHOICES = [
        ('kinyarwanda', 'Kinyarwanda'),
        ('english', 'English'),
        ('french', 'French'),
    ]
    
    language = models.CharField(
        max_length=20,
        choices=LANGUAGE_CHOICES,
        default='kinyarwanda',
        help_text="Content language"
    )
    
    class Meta:
        abstract = True


class StatusModel(models.Model):
    """
    Abstract model for entities with status tracking
    """
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('pending', 'Pending'),
        ('suspended', 'Suspended'),
        ('archived', 'Archived'),
    ]
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active',
        help_text="Current status"
    )
    status_changed_at = models.DateTimeField(auto_now=True)
    status_reason = models.TextField(
        blank=True,
        help_text="Reason for status change"
    )
    
    class Meta:
        abstract = True


class ViewCountModel(models.Model):
    """
    Abstract model for tracking view counts
    """
    view_count = models.PositiveIntegerField(
        default=0,
        help_text="Number of times viewed"
    )
    unique_view_count = models.PositiveIntegerField(
        default=0,
        help_text="Number of unique views"
    )
    last_viewed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Last time this was viewed"
    )
    
    class Meta:
        abstract = True
    
    def increment_view_count(self, is_unique=False):
        """Increment view counter"""
        self.view_count += 1
        if is_unique:
            self.unique_view_count += 1
        self.last_viewed_at = timezone.now()
        self.save(update_fields=['view_count', 'unique_view_count', 'last_viewed_at'])


class VerificationModel(models.Model):
    """
    Abstract model for entities that can be verified
    """
    is_verified = models.BooleanField(
        default=False,
        help_text="Whether this entity is verified"
    )
    verified_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When verification was completed"
    )
    verified_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_%(class)s',
        help_text="User who verified this entity"
    )
    verification_notes = models.TextField(
        blank=True,
        help_text="Notes about verification process"
    )
    
    class Meta:
        abstract = True
    
    def verify(self, verified_by_user, notes=""):
        """Mark as verified"""
        self.is_verified = True
        self.verified_at = timezone.now()
        self.verified_by = verified_by_user
        self.verification_notes = notes
        self.save()
    
    def unverify(self, notes=""):
        """Remove verification"""
        self.is_verified = False
        self.verified_at = None
        self.verified_by = None
        self.verification_notes = notes
        self.save()
