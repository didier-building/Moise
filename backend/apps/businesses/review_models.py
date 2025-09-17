"""
BusiMap Rwanda - Business Review Models
Review and rating system for businesses
"""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.postgres.fields import ArrayField
from apps.common.models import (
    TimeStampedModel, SoftDeleteModel, StatusModel, 
    VerificationModel, ViewCountModel
)


class BusinessReview(
    TimeStampedModel, SoftDeleteModel, StatusModel, 
    VerificationModel, ViewCountModel
):
    """
    Customer reviews for businesses
    """
    business = models.ForeignKey(
        'businesses.Business',
        on_delete=models.CASCADE,
        related_name='reviews',
        help_text="Business being reviewed"
    )
    reviewer = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='business_reviews',
        help_text="User who wrote the review"
    )
    
    # Rating and Review Content
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Rating from 1 to 5 stars"
    )
    title = models.CharField(
        max_length=200,
        help_text="Review title"
    )
    content = models.TextField(
        help_text="Review content"
    )
    
    # Detailed Ratings
    service_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True,
        help_text="Service quality rating"
    )
    value_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True,
        help_text="Value for money rating"
    )
    cleanliness_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True,
        help_text="Cleanliness rating"
    )
    location_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True,
        help_text="Location convenience rating"
    )
    
    # Review Metadata
    visit_date = models.DateField(
        null=True,
        blank=True,
        help_text="When the reviewer visited the business"
    )
    visit_type = models.CharField(
        max_length=20,
        choices=[
            ('first_time', 'First Time'),
            ('regular', 'Regular Customer'),
            ('returning', 'Returning Customer'),
        ],
        blank=True,
        help_text="Type of visit"
    )
    recommended = models.BooleanField(
        default=True,
        help_text="Whether reviewer recommends the business"
    )
    
    # Language and Translation
    language = models.CharField(
        max_length=5,
        choices=[
            ('en', 'English'),
            ('rw', 'Kinyarwanda'),
            ('fr', 'French'),
        ],
        default='en',
        help_text="Language of the review"
    )
    
    # Review Interaction
    helpful_count = models.PositiveIntegerField(
        default=0,
        help_text="Number of users who found this review helpful"
    )
    not_helpful_count = models.PositiveIntegerField(
        default=0,
        help_text="Number of users who found this review not helpful"
    )
    reported_count = models.PositiveIntegerField(
        default=0,
        help_text="Number of times this review was reported"
    )
    
    # Moderation
    is_featured = models.BooleanField(
        default=False,
        help_text="Whether this review is featured"
    )
    moderation_notes = models.TextField(
        blank=True,
        help_text="Internal moderation notes"
    )
    
    class Meta:
        db_table = 'business_reviews'
        unique_together = ['business', 'reviewer']
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['business', 'status']),
            models.Index(fields=['reviewer']),
            models.Index(fields=['rating']),
            models.Index(fields=['is_featured', 'status']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"Review of {self.business.name} by {self.reviewer.get_full_name()}"
    
    def save(self, *args, **kwargs):
        """Update business rating when review is saved"""
        super().save(*args, **kwargs)
        if self.status == 'active' and not self.is_deleted:
            self.business.update_rating()


class ReviewImage(TimeStampedModel, SoftDeleteModel):
    """
    Images attached to business reviews
    """
    review = models.ForeignKey(
        BusinessReview,
        on_delete=models.CASCADE,
        related_name='images',
        help_text="Review this image belongs to"
    )
    image = models.ImageField(
        upload_to='review_images/',
        help_text="Review image file"
    )
    caption = models.CharField(
        max_length=200,
        blank=True,
        help_text="Image caption"
    )
    display_order = models.PositiveIntegerField(
        default=0,
        help_text="Order for displaying images"
    )
    
    class Meta:
        db_table = 'review_images'
        ordering = ['display_order', 'created_at']
    
    def __str__(self):
        return f"Image for review of {self.review.business.name}"


class ReviewHelpfulness(TimeStampedModel):
    """
    Track user votes on review helpfulness
    """
    review = models.ForeignKey(
        BusinessReview,
        on_delete=models.CASCADE,
        related_name='helpfulness_votes',
        help_text="Review being voted on"
    )
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='review_votes',
        help_text="User voting on helpfulness"
    )
    is_helpful = models.BooleanField(
        help_text="Whether user found review helpful"
    )
    
    class Meta:
        db_table = 'review_helpfulness'
        unique_together = ['review', 'user']
    
    def __str__(self):
        helpful_text = "helpful" if self.is_helpful else "not helpful"
        return f"{self.user.get_full_name()} found review {helpful_text}"
    
    def save(self, *args, **kwargs):
        """Update review helpfulness counts"""
        super().save(*args, **kwargs)
        self.update_review_counts()
    
    def delete(self, *args, **kwargs):
        """Update review helpfulness counts on delete"""
        super().delete(*args, **kwargs)
        self.update_review_counts()
    
    def update_review_counts(self):
        """Update helpfulness counts on the review"""
        helpful_count = self.review.helpfulness_votes.filter(is_helpful=True).count()
        not_helpful_count = self.review.helpfulness_votes.filter(is_helpful=False).count()
        
        self.review.helpful_count = helpful_count
        self.review.not_helpful_count = not_helpful_count
        self.review.save(update_fields=['helpful_count', 'not_helpful_count'])


class BusinessResponse(TimeStampedModel, SoftDeleteModel, StatusModel):
    """
    Business owner responses to reviews
    """
    review = models.OneToOneField(
        BusinessReview,
        on_delete=models.CASCADE,
        related_name='business_response',
        help_text="Review being responded to"
    )
    responder = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='business_responses',
        help_text="Business owner/manager responding"
    )
    content = models.TextField(
        help_text="Response content"
    )
    language = models.CharField(
        max_length=5,
        choices=[
            ('en', 'English'),
            ('rw', 'Kinyarwanda'),
            ('fr', 'French'),
        ],
        default='en',
        help_text="Language of the response"
    )
    
    class Meta:
        db_table = 'business_responses'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Response to review of {self.review.business.name}"


class ReviewReport(TimeStampedModel, StatusModel):
    """
    Reports for inappropriate reviews
    """
    review = models.ForeignKey(
        BusinessReview,
        on_delete=models.CASCADE,
        related_name='reports',
        help_text="Review being reported"
    )
    reporter = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='review_reports',
        help_text="User reporting the review"
    )
    reason = models.CharField(
        max_length=50,
        choices=[
            ('spam', 'Spam'),
            ('fake', 'Fake Review'),
            ('inappropriate', 'Inappropriate Content'),
            ('offensive', 'Offensive Language'),
            ('harassment', 'Harassment'),
            ('copyright', 'Copyright Violation'),
            ('other', 'Other'),
        ],
        help_text="Reason for reporting"
    )
    description = models.TextField(
        blank=True,
        help_text="Additional details about the report"
    )
    admin_notes = models.TextField(
        blank=True,
        help_text="Admin notes about the report"
    )
    resolved_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When report was resolved"
    )
    resolved_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='resolved_reports',
        help_text="Admin who resolved the report"
    )
    
    class Meta:
        db_table = 'review_reports'
        unique_together = ['review', 'reporter']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Report for review of {self.review.business.name}"


class ReviewTemplate(TimeStampedModel, StatusModel):
    """
    Templates for common review responses
    """
    title = models.CharField(
        max_length=100,
        help_text="Template title"
    )
    content = models.TextField(
        help_text="Template content with placeholders"
    )
    category = models.CharField(
        max_length=50,
        choices=[
            ('thank_you', 'Thank You'),
            ('apology', 'Apology'),
            ('clarification', 'Clarification'),
            ('invitation', 'Invitation to Return'),
            ('improvement', 'Improvement Promise'),
        ],
        help_text="Template category"
    )
    language = models.CharField(
        max_length=5,
        choices=[
            ('en', 'English'),
            ('rw', 'Kinyarwanda'),
            ('fr', 'French'),
        ],
        default='en',
        help_text="Template language"
    )
    usage_count = models.PositiveIntegerField(
        default=0,
        help_text="Number of times template was used"
    )
    
    class Meta:
        db_table = 'review_templates'
        ordering = ['category', 'title']
    
    def __str__(self):
        return f"{self.title} ({self.get_language_display()})"


class ReviewAnalytics(TimeStampedModel):
    """
    Analytics data for reviews and ratings
    """
    business = models.ForeignKey(
        'businesses.Business',
        on_delete=models.CASCADE,
        related_name='review_analytics',
        help_text="Business for analytics"
    )
    date = models.DateField(
        help_text="Date for analytics data"
    )
    
    # Daily metrics
    reviews_count = models.PositiveIntegerField(
        default=0,
        help_text="Number of reviews on this date"
    )
    average_rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.00,
        help_text="Average rating on this date"
    )
    response_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00,
        help_text="Percentage of reviews responded to"
    )
    
    # Rating distribution
    rating_1_count = models.PositiveIntegerField(default=0)
    rating_2_count = models.PositiveIntegerField(default=0)
    rating_3_count = models.PositiveIntegerField(default=0)
    rating_4_count = models.PositiveIntegerField(default=0)
    rating_5_count = models.PositiveIntegerField(default=0)
    
    class Meta:
        db_table = 'review_analytics'
        unique_together = ['business', 'date']
        ordering = ['-date']
    
    def __str__(self):
        return f"Analytics for {self.business.name} on {self.date}"
