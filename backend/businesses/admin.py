"""
BusiMap Rwanda - Advanced Admin Controls
Professional admin interface with comprehensive controls
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from django.urls import reverse, path
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Count, Avg, Q
from django.utils import timezone
from datetime import datetime, timedelta

from .models import (
    BusinessCategory, Business, BusinessHours, BusinessImage, 
    BusinessReview, BusinessClaim, BusinessAnalytics, UserProfile
)


@admin.register(BusinessCategory)
class BusinessCategoryAdmin(admin.ModelAdmin):
    """Enhanced business category administration"""
    
    list_display = ['name', 'name_rw', 'name_fr', 'business_count', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'name_rw', 'name_fr', 'description']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at', 'business_count']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'description', 'icon', 'is_active')
        }),
        ('Multilingual Names', {
            'fields': ('name_rw', 'name_fr'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at', 'business_count'),
            'classes': ('collapse',)
        })
    )
    
    def business_count(self, obj):
        """Count of businesses in this category"""
        count = obj.businesses.filter(is_active=True).count()
        if count > 0:
            url = reverse('admin:businesses_business_changelist')
            return format_html(
                '<a href="{}?category__id__exact={}">{} businesses</a>',
                url, obj.id, count
            )
        return '0 businesses'
    business_count.short_description = 'Active Businesses'
    
    actions = ['activate_categories', 'deactivate_categories']
    
    def activate_categories(self, request, queryset):
        """Bulk activate categories"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} categories activated.')
    activate_categories.short_description = 'Activate selected categories'
    
    def deactivate_categories(self, request, queryset):
        """Bulk deactivate categories"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} categories deactivated.')
    deactivate_categories.short_description = 'Deactivate selected categories'


class BusinessHoursInline(admin.TabularInline):
    """Inline admin for business hours"""
    model = BusinessHours
    extra = 7
    max_num = 7
    fields = ['day_of_week', 'opening_time', 'closing_time', 'is_closed']


class BusinessImageInline(admin.TabularInline):
    """Inline admin for business images"""
    model = BusinessImage
    extra = 1
    fields = ['image', 'caption', 'is_primary', 'order']
    readonly_fields = ['uploaded_at']


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    """Comprehensive business administration"""
    
    list_display = [
        'name', 'category', 'owner', 'location_display', 'status_display',
        'rating_display', 'view_count', 'is_verified', 'created_at'
    ]
    list_filter = [
        'category', 'is_active', 'is_verified', 'is_featured',
        'created_at', 'price_range'
    ]
    search_fields = ['name', 'description', 'address', 'owner__username', 'phone_number']
    readonly_fields = [
        'created_at', 'updated_at', 'view_count', 'average_rating',
        'total_reviews', 'slug'
    ]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'category', 'owner', 'description')
        }),
        ('Contact & Location', {
            'fields': ('phone_number', 'email', 'website', 'address', 'location')
        }),
        ('Business Details', {
            'fields': ('price_range', 'tags', 'amenities')
        }),
        ('Status & Verification', {
            'fields': ('is_active', 'is_verified', 'is_featured', 'verification_notes')
        }),
        ('Statistics', {
            'fields': ('view_count', 'average_rating', 'total_reviews'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    inlines = [BusinessHoursInline, BusinessImageInline]
    
    def location_display(self, obj):
        """Display location coordinates"""
        if obj.location:
            return f"{obj.location.y:.4f}, {obj.location.x:.4f}"
        return "No location"
    location_display.short_description = 'Location (Lat, Lng)'
    
    def status_display(self, obj):
        """Display business status with colors"""
        if obj.is_active:
            if obj.is_verified:
                return format_html(
                    '<span style="color: green;">✓ Active & Verified</span>'
                )
            else:
                return format_html(
                    '<span style="color: orange;">Active (Unverified)</span>'
                )
        else:
            return format_html(
                '<span style="color: red;">Inactive</span>'
            )
    status_display.short_description = 'Status'
    
    def rating_display(self, obj):
        """Display rating with stars"""
        if obj.average_rating:
            stars = '★' * int(obj.average_rating) + '☆' * (5 - int(obj.average_rating))
            return format_html(
                f'{stars} ({obj.average_rating:.1f})'
            )
        return 'No ratings'
    rating_display.short_description = 'Rating'
    
    def total_reviews(self, obj):
        """Count total reviews"""
        return obj.reviews.count()
    total_reviews.short_description = 'Total Reviews'
    
    actions = [
        'verify_businesses', 'unverify_businesses', 'feature_businesses',
        'unfeature_businesses', 'activate_businesses', 'deactivate_businesses'
    ]
    
    def verify_businesses(self, request, queryset):
        """Bulk verify businesses"""
        updated = queryset.update(is_verified=True)
        self.message_user(request, f'{updated} businesses verified.')
    verify_businesses.short_description = 'Verify selected businesses'
    
    def unverify_businesses(self, request, queryset):
        """Bulk unverify businesses"""
        updated = queryset.update(is_verified=False)
        self.message_user(request, f'{updated} businesses unverified.')
    unverify_businesses.short_description = 'Unverify selected businesses'
    
    def feature_businesses(self, request, queryset):
        """Bulk feature businesses"""
        updated = queryset.update(is_featured=True)
        self.message_user(request, f'{updated} businesses featured.')
    feature_businesses.short_description = 'Feature selected businesses'
    
    def unfeature_businesses(self, request, queryset):
        """Bulk unfeature businesses"""
        updated = queryset.update(is_featured=False)
        self.message_user(request, f'{updated} businesses unfeatured.')
    unfeature_businesses.short_description = 'Unfeature selected businesses'
    
    def activate_businesses(self, request, queryset):
        """Bulk activate businesses"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} businesses activated.')
    activate_businesses.short_description = 'Activate selected businesses'
    
    def deactivate_businesses(self, request, queryset):
        """Bulk deactivate businesses"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} businesses deactivated.')
    deactivate_businesses.short_description = 'Deactivate selected businesses'


@admin.register(BusinessReview)
class BusinessReviewAdmin(admin.ModelAdmin):
    """Business review moderation"""
    
    list_display = [
        'business', 'user', 'rating', 'sentiment_display', 
        'is_approved', 'is_flagged', 'created_at'
    ]
    list_filter = [
        'rating', 'is_approved', 'is_flagged', 'created_at',
        'business__category'
    ]
    search_fields = [
        'business__name', 'user__username', 'comment'
    ]
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Review Details', {
            'fields': ('business', 'user', 'rating', 'comment')
        }),
        ('Moderation', {
            'fields': ('is_approved', 'is_flagged', 'moderation_notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def sentiment_display(self, obj):
        """Display sentiment analysis"""
        if obj.rating >= 4:
            return format_html('<span style="color: green;">Positive</span>')
        elif obj.rating >= 3:
            return format_html('<span style="color: orange;">Neutral</span>')
        else:
            return format_html('<span style="color: red;">Negative</span>')
    sentiment_display.short_description = 'Sentiment'
    
    actions = ['approve_reviews', 'reject_reviews', 'flag_reviews', 'unflag_reviews']
    
    def approve_reviews(self, request, queryset):
        """Bulk approve reviews"""
        updated = queryset.update(is_approved=True, is_flagged=False)
        self.message_user(request, f'{updated} reviews approved.')
    approve_reviews.short_description = 'Approve selected reviews'
    
    def reject_reviews(self, request, queryset):
        """Bulk reject reviews"""
        updated = queryset.update(is_approved=False)
        self.message_user(request, f'{updated} reviews rejected.')
    reject_reviews.short_description = 'Reject selected reviews'
    
    def flag_reviews(self, request, queryset):
        """Bulk flag reviews"""
        updated = queryset.update(is_flagged=True)
        self.message_user(request, f'{updated} reviews flagged for review.')
    flag_reviews.short_description = 'Flag selected reviews'
    
    def unflag_reviews(self, request, queryset):
        """Bulk unflag reviews"""
        updated = queryset.update(is_flagged=False)
        self.message_user(request, f'{updated} reviews unflagged.')
    unflag_reviews.short_description = 'Unflag selected reviews'


@admin.register(BusinessClaim)
class BusinessClaimAdmin(admin.ModelAdmin):
    """Business claim management"""
    
    list_display = [
        'business', 'user', 'status_display', 'created_at', 'processed_at'
    ]
    list_filter = ['status', 'created_at', 'processed_at']
    search_fields = ['business__name', 'user__username', 'message']
    readonly_fields = ['created_at', 'processed_at']
    
    fieldsets = (
        ('Claim Details', {
            'fields': ('business', 'user', 'message', 'proof_documents')
        }),
        ('Processing', {
            'fields': ('status', 'admin_notes', 'processed_by', 'processed_at')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        })
    )
    
    def status_display(self, obj):
        """Display claim status with colors"""
        status_colors = {
            'pending': 'orange',
            'approved': 'green',
            'rejected': 'red'
        }
        color = status_colors.get(obj.status, 'black')
        return format_html(
            f'<span style="color: {color};">{obj.get_status_display()}</span>'
        )
    status_display.short_description = 'Status'
    
    actions = ['approve_claims', 'reject_claims']
    
    def approve_claims(self, request, queryset):
        """Bulk approve claims"""
        for claim in queryset.filter(status='pending'):
            claim.status = 'approved'
            claim.processed_by = request.user
            claim.processed_at = timezone.now()
            claim.save()
            
            # Transfer business ownership
            claim.business.owner = claim.user
            claim.business.save()
        
        self.message_user(request, f'Approved {queryset.count()} claims.')
    approve_claims.short_description = 'Approve selected claims'
    
    def reject_claims(self, request, queryset):
        """Bulk reject claims"""
        updated = queryset.update(
            status='rejected',
            processed_by=request.user,
            processed_at=timezone.now()
        )
        self.message_user(request, f'{updated} claims rejected.')
    reject_claims.short_description = 'Reject selected claims'


@admin.register(BusinessAnalytics)
class BusinessAnalyticsAdmin(admin.ModelAdmin):
    """Business analytics administration"""
    
    list_display = ['business', 'date', 'views', 'clicks', 'calls', 'directions']
    list_filter = ['date', 'business__category']
    search_fields = ['business__name']
    date_hierarchy = 'date'
    
    def has_add_permission(self, request):
        """Disable manual addition of analytics"""
        return False
    
    def has_change_permission(self, request, obj=None):
        """Disable editing of analytics"""
        return False


class UserProfileInline(admin.StackedInline):
    """Inline admin for user profiles"""
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'


class CustomUserAdmin(UserAdmin):
    """Enhanced user administration"""
    
    inlines = [UserProfileInline]
    list_display = [
        'username', 'email', 'first_name', 'last_name',
        'business_count', 'review_count', 'is_active', 'date_joined'
    ]
    
    def business_count(self, obj):
        """Count user's businesses"""
        count = obj.owned_businesses.count()
        if count > 0:
            url = reverse('admin:businesses_business_changelist')
            return format_html(
                '<a href="{}?owner__id__exact={}">{} businesses</a>',
                url, obj.id, count
            )
        return '0 businesses'
    business_count.short_description = 'Businesses'
    
    def review_count(self, obj):
        """Count user's reviews"""
        return obj.reviews.count()
    review_count.short_description = 'Reviews'


# Unregister default User admin and register custom one
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)


class AdminDashboard:
    """Custom admin dashboard with analytics"""
    
    def __init__(self):
        self.admin_site = admin.site
    
    def get_dashboard_context(self):
        """Get dashboard analytics context"""
        today = timezone.now().date()
        week_ago = today - timedelta(days=7)
        month_ago = today - timedelta(days=30)
        
        context = {
            'total_businesses': Business.objects.filter(is_active=True).count(),
            'total_users': User.objects.filter(is_active=True).count(),
            'total_reviews': BusinessReview.objects.filter(is_approved=True).count(),
            'pending_claims': BusinessClaim.objects.filter(status='pending').count(),
            
            # Weekly stats
            'new_businesses_week': Business.objects.filter(
                created_at__date__gte=week_ago
            ).count(),
            'new_users_week': User.objects.filter(
                date_joined__date__gte=week_ago
            ).count(),
            'new_reviews_week': BusinessReview.objects.filter(
                created_at__date__gte=week_ago
            ).count(),
            
            # Monthly stats
            'new_businesses_month': Business.objects.filter(
                created_at__date__gte=month_ago
            ).count(),
            'new_users_month': User.objects.filter(
                date_joined__date__gte=month_ago
            ).count(),
            
            # Category stats
            'category_stats': BusinessCategory.objects.annotate(
                business_count=Count('businesses', filter=Q(businesses__is_active=True))
            ).order_by('-business_count')[:5],
            
            # Top rated businesses
            'top_businesses': Business.objects.filter(
                is_active=True, average_rating__isnull=False
            ).order_by('-average_rating')[:10],
            
            # Recent activities
            'recent_businesses': Business.objects.filter(
                is_active=True
            ).order_by('-created_at')[:10],
            'recent_reviews': BusinessReview.objects.filter(
                is_approved=True
            ).order_by('-created_at')[:10],
            'flagged_reviews': BusinessReview.objects.filter(
                is_flagged=True
            ).order_by('-created_at')[:5],
        }
        
        return context


# Customize admin site headers
admin.site.site_header = 'BusiMap Rwanda Administration'
admin.site.site_title = 'BusiMap Admin'
admin.site.index_title = 'Welcome to BusiMap Rwanda Admin'


# Custom admin views
def admin_dashboard_view(request):
    """Custom admin dashboard view"""
    dashboard = AdminDashboard()
    context = dashboard.get_dashboard_context()
    context.update(admin.site.each_context(request))
    
    return render(request, 'admin/dashboard.html', context)


def business_analytics_view(request):
    """Business analytics view"""
    businesses = Business.objects.filter(is_active=True).annotate(
        total_views=Count('analytics__views'),
        avg_rating=Avg('reviews__rating')
    ).order_by('-total_views')[:20]
    
    context = {
        'businesses': businesses,
        'title': 'Business Analytics'
    }
    context.update(admin.site.each_context(request))
    
    return render(request, 'admin/business_analytics.html', context)


# Custom URL patterns for admin
def get_admin_urls():
    """Get custom admin URLs"""
    urls = [
        path('dashboard/', admin_dashboard_view, name='admin_dashboard'),
        path('analytics/', business_analytics_view, name='business_analytics'),
    ]
    return urls


# Override admin site URLs
original_get_urls = admin.site.get_urls

def custom_get_urls():
    urls = original_get_urls()
    custom_urls = get_admin_urls()
    return custom_urls + urls

admin.site.get_urls = custom_get_urls
