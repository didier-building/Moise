"""
BusiMap Rwanda - Business Admin
Django admin configuration for business models
"""

from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.db.models import Count, Avg
from .models import (
    Business, BusinessCategory, BusinessImage, BusinessHours,
    BusinessSpecialHours, BusinessClaim
)
from .review_models import (
    BusinessReview, ReviewImage, BusinessResponse,
    ReviewHelpfulness, ReviewReport, ReviewTemplate
)


@admin.register(BusinessCategory)
class BusinessCategoryAdmin(admin.ModelAdmin):
    """
    Admin interface for business categories
    """
    list_display = [
        'name', 'parent', 'business_count', 'display_order', 
        'is_active', 'created_at'
    ]
    list_filter = ['is_active', 'parent', 'created_at']
    search_fields = ['name', 'description', 'kinyarwanda_name', 'french_name']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['display_order', 'name']
    list_editable = ['display_order', 'is_active']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'description', 'icon', 'parent')
        }),
        ('Multilingual Names', {
            'fields': ('kinyarwanda_name', 'french_name'),
            'classes': ('collapse',)
        }),
        ('Settings', {
            'fields': ('display_order', 'is_active')
        })
    )
    
    def business_count(self, obj):
        """Get number of active businesses in category"""
        return obj.businesses.filter(status='active', is_deleted=False).count()
    business_count.short_description = 'Businesses'
    
    def get_queryset(self, request):
        """Optimize queryset with prefetch"""
        return super().get_queryset(request).select_related('parent')


class BusinessImageInline(admin.TabularInline):
    """
    Inline admin for business images
    """
    model = BusinessImage
    extra = 1
    max_num = 10
    fields = ['image', 'caption', 'is_primary', 'image_type', 'display_order']
    
    def get_queryset(self, request):
        return super().get_queryset(request).filter(is_deleted=False)


class BusinessHoursInline(admin.TabularInline):
    """
    Inline admin for business hours
    """
    model = BusinessHours
    extra = 0
    max_num = 7
    fields = ['day_of_week', 'is_closed', 'open_time', 'close_time', 'break_start', 'break_end']


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    """
    Admin interface for businesses
    """
    list_display = [
        'name', 'category', 'owner', 'province', 'district',
        'rating_display', 'review_count', 'status', 'is_verified',
        'view_count', 'created_at'
    ]
    list_filter = [
        'status', 'is_verified', 'category', 'province',
        'price_range', 'created_at', 'has_parking', 'has_wifi'
    ]
    search_fields = [
        'name', 'description', 'owner__email', 'owner__first_name',
        'owner__last_name', 'phone_number', 'email'
    ]
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = [
        'rating_average', 'rating_count', 'total_views', 'monthly_views',
        'total_calls', 'total_directions', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        ('Basic Information', {
            'fields': (
                'name', 'slug', 'description', 'short_description',
                'category', 'subcategories', 'owner', 'managers'
            )
        }),
        ('Contact Information', {
            'fields': (
                'phone_number', 'secondary_phone', 'email', 'website',
                'whatsapp_number'
            )
        }),
        ('Location', {
            'fields': (
                'latitude', 'longitude', 'street_address', 'building_name',
                'district', 'sector', 'cell', 'village', 'province', 'postal_code'
            )
        }),
        ('Business Details', {
            'fields': (
                'opening_hours', 'timezone', 'price_range',
                'services_offered', 'payment_methods', 'languages_spoken'
            )
        }),
        ('Features', {
            'fields': (
                'has_parking', 'has_wifi', 'is_wheelchair_accessible',
                'has_delivery', 'accepts_credit_cards'
            ),
            'classes': ('collapse',)
        }),
        ('Registration', {
            'fields': (
                'license_number', 'tax_id', 'registration_date'
            ),
            'classes': ('collapse',)
        }),
        ('Social Media', {
            'fields': (
                'facebook_url', 'twitter_url', 'instagram_url'
            ),
            'classes': ('collapse',)
        }),
        ('Status & Verification', {
            'fields': (
                'status', 'is_verified', 'verification_status',
                'verified_at', 'verified_by', 'verification_notes'
            )
        }),
        ('Analytics', {
            'fields': (
                'rating_average', 'rating_count', 'total_views',
                'monthly_views', 'total_calls', 'total_directions'
            ),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    inlines = [BusinessImageInline, BusinessHoursInline]
    
    actions = ['verify_businesses', 'activate_businesses', 'deactivate_businesses']
    
    def rating_display(self, obj):
        """Display rating with stars"""
        if obj.rating_count > 0:
            stars = '★' * int(obj.rating_average)
            stars += '☆' * (5 - int(obj.rating_average))
            return format_html(
                '<span title="{:.2f}/5.0">{}</span>',
                obj.rating_average, stars
            )
        return '-'
    rating_display.short_description = 'Rating'
    
    def review_count(self, obj):
        """Get number of reviews"""
        return obj.reviews.filter(status='active', is_deleted=False).count()
    review_count.short_description = 'Reviews'
    
    def verify_businesses(self, request, queryset):
        """Bulk verify businesses"""
        count = queryset.update(
            is_verified=True,
            verification_status='verified',
            verified_by=request.user
        )
        self.message_user(request, f'{count} businesses verified successfully.')
    verify_businesses.short_description = 'Verify selected businesses'
    
    def activate_businesses(self, request, queryset):
        """Bulk activate businesses"""
        count = queryset.update(status='active')
        self.message_user(request, f'{count} businesses activated successfully.')
    activate_businesses.short_description = 'Activate selected businesses'
    
    def deactivate_businesses(self, request, queryset):
        """Bulk deactivate businesses"""
        count = queryset.update(status='inactive')
        self.message_user(request, f'{count} businesses deactivated successfully.')
    deactivate_businesses.short_description = 'Deactivate selected businesses'
    
    def get_queryset(self, request):
        """Optimize queryset"""
        return super().get_queryset(request).select_related(
            'category', 'owner'
        ).prefetch_related('subcategories', 'managers')


class ReviewImageInline(admin.TabularInline):
    """
    Inline admin for review images
    """
    model = ReviewImage
    extra = 1
    max_num = 5
    fields = ['image', 'caption', 'display_order']


@admin.register(BusinessReview)
class BusinessReviewAdmin(admin.ModelAdmin):
    """
    Admin interface for business reviews
    """
    list_display = [
        'business', 'reviewer', 'rating', 'title_short',
        'recommended', 'status', 'is_featured',
        'helpful_count', 'created_at'
    ]
    list_filter = [
        'rating', 'recommended', 'status', 'is_featured',
        'language', 'visit_type', 'created_at'
    ]
    search_fields = [
        'title', 'content', 'business__name',
        'reviewer__email', 'reviewer__first_name', 'reviewer__last_name'
    ]
    readonly_fields = [
        'helpful_count', 'not_helpful_count', 'reported_count',
        'view_count', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        ('Review Information', {
            'fields': (
                'business', 'reviewer', 'rating', 'title', 'content'
            )
        }),
        ('Detailed Ratings', {
            'fields': (
                'service_rating', 'value_rating', 'cleanliness_rating', 'location_rating'
            ),
            'classes': ('collapse',)
        }),
        ('Visit Details', {
            'fields': (
                'visit_date', 'visit_type', 'recommended', 'language'
            )
        }),
        ('Interaction Stats', {
            'fields': (
                'helpful_count', 'not_helpful_count', 'reported_count', 'view_count'
            ),
            'classes': ('collapse',)
        }),
        ('Moderation', {
            'fields': (
                'status', 'is_featured', 'verification_status',
                'moderation_notes'
            )
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    inlines = [ReviewImageInline]
    
    actions = ['approve_reviews', 'feature_reviews', 'unfeature_reviews']
    
    def title_short(self, obj):
        """Shortened title for display"""
        return obj.title[:50] + '...' if len(obj.title) > 50 else obj.title
    title_short.short_description = 'Title'
    
    def approve_reviews(self, request, queryset):
        """Bulk approve reviews"""
        count = queryset.update(status='active')
        self.message_user(request, f'{count} reviews approved successfully.')
    approve_reviews.short_description = 'Approve selected reviews'
    
    def feature_reviews(self, request, queryset):
        """Bulk feature reviews"""
        count = queryset.update(is_featured=True)
        self.message_user(request, f'{count} reviews featured successfully.')
    feature_reviews.short_description = 'Feature selected reviews'
    
    def unfeature_reviews(self, request, queryset):
        """Bulk unfeature reviews"""
        count = queryset.update(is_featured=False)
        self.message_user(request, f'{count} reviews unfeatured successfully.')
    unfeature_reviews.short_description = 'Unfeature selected reviews'
    
    def get_queryset(self, request):
        """Optimize queryset"""
        return super().get_queryset(request).select_related(
            'business', 'reviewer'
        )


@admin.register(BusinessResponse)
class BusinessResponseAdmin(admin.ModelAdmin):
    """
    Admin interface for business responses
    """
    list_display = [
        'review_business', 'responder', 'content_short',
        'language', 'status', 'created_at'
    ]
    list_filter = ['status', 'language', 'created_at']
    search_fields = [
        'content', 'review__business__name',
        'responder__email', 'responder__first_name', 'responder__last_name'
    ]
    readonly_fields = ['created_at', 'updated_at']
    
    def review_business(self, obj):
        """Get business name from review"""
        return obj.review.business.name
    review_business.short_description = 'Business'
    
    def content_short(self, obj):
        """Shortened content for display"""
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_short.short_description = 'Response'
    
    def get_queryset(self, request):
        """Optimize queryset"""
        return super().get_queryset(request).select_related(
            'review__business', 'responder'
        )


@admin.register(BusinessClaim)
class BusinessClaimAdmin(admin.ModelAdmin):
    """
    Admin interface for business claims
    """
    list_display = [
        'business', 'claimant', 'claim_method',
        'status', 'created_at', 'approved_at'
    ]
    list_filter = ['claim_method', 'status', 'created_at']
    search_fields = [
        'business__name', 'claimant__email',
        'claimant__first_name', 'claimant__last_name'
    ]
    readonly_fields = ['verification_code', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Claim Information', {
            'fields': (
                'business', 'claimant', 'claim_method',
                'verification_code', 'documents'
            )
        }),
        ('Status & Approval', {
            'fields': (
                'status', 'admin_notes', 'approved_at',
                'approved_by'
            )
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    actions = ['approve_claims', 'reject_claims']
    
    def approve_claims(self, request, queryset):
        """Bulk approve claims"""
        from django.utils import timezone
        count = 0
        for claim in queryset.filter(status='pending'):
            claim.status = 'approved'
            claim.approved_at = timezone.now()
            claim.approved_by = request.user
            claim.save()
            
            # Update business ownership
            business = claim.business
            business.owner = claim.claimant
            business.is_verified = True
            business.verification_status = 'verified'
            business.verified_by = request.user
            business.verified_at = timezone.now()
            business.save()
            
            count += 1
        
        self.message_user(request, f'{count} claims approved successfully.')
    approve_claims.short_description = 'Approve selected claims'
    
    def reject_claims(self, request, queryset):
        """Bulk reject claims"""
        count = queryset.update(status='rejected')
        self.message_user(request, f'{count} claims rejected.')
    reject_claims.short_description = 'Reject selected claims'
    
    def get_queryset(self, request):
        """Optimize queryset"""
        return super().get_queryset(request).select_related(
            'business', 'claimant', 'approved_by'
        )


@admin.register(ReviewReport)
class ReviewReportAdmin(admin.ModelAdmin):
    """
    Admin interface for review reports
    """
    list_display = [
        'review_business', 'reporter', 'reason',
        'status', 'created_at', 'resolved_at'
    ]
    list_filter = ['reason', 'status', 'created_at']
    search_fields = [
        'review__business__name', 'reporter__email',
        'description', 'admin_notes'
    ]
    readonly_fields = ['created_at']
    
    def review_business(self, obj):
        """Get business name from review"""
        return obj.review.business.name
    review_business.short_description = 'Business'
    
    actions = ['resolve_reports', 'dismiss_reports']
    
    def resolve_reports(self, request, queryset):
        """Bulk resolve reports"""
        from django.utils import timezone
        count = queryset.update(
            status='resolved',
            resolved_at=timezone.now(),
            resolved_by=request.user
        )
        self.message_user(request, f'{count} reports resolved.')
    resolve_reports.short_description = 'Resolve selected reports'
    
    def dismiss_reports(self, request, queryset):
        """Bulk dismiss reports"""
        from django.utils import timezone
        count = queryset.update(
            status='dismissed',
            resolved_at=timezone.now(),
            resolved_by=request.user
        )
        self.message_user(request, f'{count} reports dismissed.')
    dismiss_reports.short_description = 'Dismiss selected reports'


@admin.register(ReviewTemplate)
class ReviewTemplateAdmin(admin.ModelAdmin):
    """
    Admin interface for review templates
    """
    list_display = [
        'title', 'category', 'language',
        'usage_count', 'status', 'created_at'
    ]
    list_filter = ['category', 'language', 'status']
    search_fields = ['title', 'content']
    readonly_fields = ['usage_count', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Template Information', {
            'fields': ('title', 'content', 'category', 'language')
        }),
        ('Settings', {
            'fields': ('status', 'usage_count')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


# Customize admin site
admin.site.site_header = 'BusiMap Rwanda Administration'
admin.site.site_title = 'BusiMap Rwanda Admin'
admin.site.index_title = 'Welcome to BusiMap Rwanda Administration'
