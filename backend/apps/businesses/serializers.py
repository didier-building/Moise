"""
BusiMap Rwanda - Business Serializers
Django REST Framework serializers for business data
"""

from rest_framework import serializers
from rest_framework_gis.serializers import GeoFeatureModelSerializer
from django.contrib.gis.geos import Point
from django.db.models import Avg, Count, Q
from .models import (
    Business, BusinessCategory, BusinessImage, BusinessHours,
    BusinessSpecialHours, BusinessClaim
)
from .review_models import (
    BusinessReview, ReviewImage, BusinessResponse, 
    ReviewHelpfulness, ReviewReport
)
from apps.users.serializers import UserBasicSerializer


class BusinessCategorySerializer(serializers.ModelSerializer):
    """
    Serializer for business categories
    """
    subcategories = serializers.SerializerMethodField()
    business_count = serializers.SerializerMethodField()
    
    class Meta:
        model = BusinessCategory
        fields = [
            'id', 'name', 'slug', 'description', 'icon',
            'parent', 'display_order', 'is_active',
            'kinyarwanda_name', 'french_name',
            'subcategories', 'business_count'
        ]
        read_only_fields = ['id', 'subcategories', 'business_count']
    
    def get_subcategories(self, obj):
        """Get child categories"""
        if hasattr(obj, 'prefetched_subcategories'):
            subcategories = obj.prefetched_subcategories
        else:
            subcategories = obj.get_children()
        
        return BusinessCategorySerializer(subcategories, many=True).data
    
    def get_business_count(self, obj):
        """Get number of businesses in this category"""
        return obj.businesses.filter(
            status='active',
            is_deleted=False
        ).count()


class BusinessImageSerializer(serializers.ModelSerializer):
    """
    Serializer for business images
    """
    image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = BusinessImage
        fields = [
            'id', 'image', 'image_url', 'caption', 'alt_text',
            'is_primary', 'display_order', 'image_type'
        ]
        read_only_fields = ['id']
    
    def get_image_url(self, obj):
        """Get full image URL"""
        if obj.image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None


class BusinessHoursSerializer(serializers.ModelSerializer):
    """
    Serializer for business hours
    """
    is_open_now = serializers.SerializerMethodField()
    
    class Meta:
        model = BusinessHours
        fields = [
            'id', 'day_of_week', 'is_closed', 'open_time',
            'close_time', 'break_start', 'break_end', 'notes',
            'is_open_now'
        ]
        read_only_fields = ['id', 'is_open_now']
    
    def get_is_open_now(self, obj):
        """Check if business is open right now"""
        from django.utils import timezone
        now = timezone.now()
        current_day = now.strftime('%A').lower()
        
        if obj.day_of_week == current_day:
            if obj.is_closed:
                return False
            
            current_time = now.time()
            if obj.open_time and obj.close_time:
                if obj.break_start and obj.break_end:
                    # Handle break time
                    return (obj.open_time <= current_time < obj.break_start) or \
                           (obj.break_end < current_time <= obj.close_time)
                else:
                    return obj.open_time <= current_time <= obj.close_time
        
        return None


class BusinessListSerializer(serializers.ModelSerializer):
    """
    Simplified serializer for business listings
    """
    category = BusinessCategorySerializer(read_only=True)
    primary_image = serializers.SerializerMethodField()
    distance = serializers.SerializerMethodField()
    is_open_now = serializers.SerializerMethodField()
    rating_summary = serializers.SerializerMethodField()
    
    class Meta:
        model = Business
        fields = [
            'id', 'name', 'slug', 'short_description',
            'category', 'latitude', 'longitude', 'full_address',
            'phone_number', 'rating_average', 'rating_count',
            'price_range', 'is_verified', 'primary_image',
            'distance', 'is_open_now', 'rating_summary',
            'view_count', 'status'
        ]
        read_only_fields = ['id', 'rating_average', 'rating_count', 'view_count']
    
    def get_primary_image(self, obj):
        """Get primary business image"""
        primary_image = obj.images.filter(is_primary=True, is_deleted=False).first()
        if primary_image:
            return BusinessImageSerializer(primary_image, context=self.context).data
        
        # Fallback to first image
        first_image = obj.images.filter(is_deleted=False).first()
        if first_image:
            return BusinessImageSerializer(first_image, context=self.context).data
        
        return None
    
    def get_distance(self, obj):
        """Calculate distance from user location"""
        user_lat = self.context.get('user_latitude')
        user_lon = self.context.get('user_longitude')
        
        if user_lat and user_lon and obj.latitude and obj.longitude:
            distance = obj.get_distance_from(user_lat, user_lon)
            return round(distance, 2) if distance else None
        
        return None
    
    def get_is_open_now(self, obj):
        """Check if business is open now"""
        return obj.is_open_now()
    
    def get_rating_summary(self, obj):
        """Get rating summary statistics"""
        reviews = obj.reviews.filter(status='active', is_deleted=False)
        
        if not reviews.exists():
            return None
        
        summary = reviews.aggregate(
            total_reviews=Count('id'),
            five_star=Count('id', filter=Q(rating=5)),
            four_star=Count('id', filter=Q(rating=4)),
            three_star=Count('id', filter=Q(rating=3)),
            two_star=Count('id', filter=Q(rating=2)),
            one_star=Count('id', filter=Q(rating=1)),
        )
        
        return {
            'total_reviews': summary['total_reviews'],
            'distribution': {
                '5': summary['five_star'],
                '4': summary['four_star'],
                '3': summary['three_star'],
                '2': summary['two_star'],
                '1': summary['one_star'],
            }
        }


class BusinessDetailSerializer(serializers.ModelSerializer):
    """
    Detailed serializer for business details
    """
    category = BusinessCategorySerializer(read_only=True)
    subcategories = BusinessCategorySerializer(many=True, read_only=True)
    owner = UserBasicSerializer(read_only=True)
    managers = UserBasicSerializer(many=True, read_only=True)
    images = BusinessImageSerializer(many=True, read_only=True)
    detailed_hours = BusinessHoursSerializer(many=True, read_only=True)
    distance = serializers.SerializerMethodField()
    is_open_now = serializers.SerializerMethodField()
    recent_reviews = serializers.SerializerMethodField()
    rating_summary = serializers.SerializerMethodField()
    amenities = serializers.SerializerMethodField()
    
    class Meta:
        model = Business
        fields = [
            'id', 'name', 'slug', 'description', 'short_description',
            'category', 'subcategories', 'owner', 'managers',
            'phone_number', 'secondary_phone', 'email', 'website',
            'latitude', 'longitude', 'full_address',
            'street_address', 'building_name', 'district', 'sector',
            'cell', 'village', 'province', 'postal_code',
            'opening_hours', 'timezone', 'detailed_hours',
            'price_range', 'services_offered', 'payment_methods',
            'license_number', 'tax_id', 'registration_date',
            'facebook_url', 'twitter_url', 'instagram_url', 'whatsapp_number',
            'languages_spoken', 'rating_average', 'rating_count',
            'total_views', 'monthly_views', 'total_calls', 'total_directions',
            'is_verified', 'verification_status', 'verified_at',
            'status', 'created_at', 'updated_at',
            'images', 'distance', 'is_open_now', 'recent_reviews',
            'rating_summary', 'amenities'
        ]
        read_only_fields = [
            'id', 'rating_average', 'rating_count', 'total_views',
            'monthly_views', 'total_calls', 'total_directions',
            'verified_at', 'created_at', 'updated_at'
        ]
    
    def get_distance(self, obj):
        """Calculate distance from user location"""
        user_lat = self.context.get('user_latitude')
        user_lon = self.context.get('user_longitude')
        
        if user_lat and user_lon and obj.latitude and obj.longitude:
            distance = obj.get_distance_from(user_lat, user_lon)
            return round(distance, 2) if distance else None
        
        return None
    
    def get_is_open_now(self, obj):
        """Check if business is open now"""
        return obj.is_open_now()
    
    def get_recent_reviews(self, obj):
        """Get recent reviews"""
        from .review_serializers import BusinessReviewListSerializer
        recent_reviews = obj.reviews.filter(
            status='active',
            is_deleted=False
        ).order_by('-created_at')[:5]
        
        return BusinessReviewListSerializer(recent_reviews, many=True).data
    
    def get_rating_summary(self, obj):
        """Get detailed rating summary"""
        reviews = obj.reviews.filter(status='active', is_deleted=False)
        
        if not reviews.exists():
            return None
        
        summary = reviews.aggregate(
            total_reviews=Count('id'),
            avg_service=Avg('service_rating'),
            avg_value=Avg('value_rating'),
            avg_cleanliness=Avg('cleanliness_rating'),
            avg_location=Avg('location_rating'),
            five_star=Count('id', filter=Q(rating=5)),
            four_star=Count('id', filter=Q(rating=4)),
            three_star=Count('id', filter=Q(rating=3)),
            two_star=Count('id', filter=Q(rating=2)),
            one_star=Count('id', filter=Q(rating=1)),
            recommended_count=Count('id', filter=Q(recommended=True)),
        )
        
        total = summary['total_reviews']
        
        return {
            'total_reviews': total,
            'average_ratings': {
                'overall': float(obj.rating_average),
                'service': round(float(summary['avg_service'] or 0), 2),
                'value': round(float(summary['avg_value'] or 0), 2),
                'cleanliness': round(float(summary['avg_cleanliness'] or 0), 2),
                'location': round(float(summary['avg_location'] or 0), 2),
            },
            'distribution': {
                '5': {'count': summary['five_star'], 'percentage': round((summary['five_star'] / total) * 100, 1) if total > 0 else 0},
                '4': {'count': summary['four_star'], 'percentage': round((summary['four_star'] / total) * 100, 1) if total > 0 else 0},
                '3': {'count': summary['three_star'], 'percentage': round((summary['three_star'] / total) * 100, 1) if total > 0 else 0},
                '2': {'count': summary['two_star'], 'percentage': round((summary['two_star'] / total) * 100, 1) if total > 0 else 0},
                '1': {'count': summary['one_star'], 'percentage': round((summary['one_star'] / total) * 100, 1) if total > 0 else 0},
            },
            'recommendation_percentage': round((summary['recommended_count'] / total) * 100, 1) if total > 0 else 0
        }
    
    def get_amenities(self, obj):
        """Get business amenities"""
        return {
            'parking': obj.has_parking,
            'wifi': obj.has_wifi,
            'wheelchair_accessible': obj.is_wheelchair_accessible,
            'delivery': obj.has_delivery,
            'credit_cards': obj.accepts_credit_cards,
        }


class BusinessCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating and updating businesses
    """
    category_id = serializers.UUIDField(write_only=True)
    subcategory_ids = serializers.ListField(
        child=serializers.UUIDField(),
        write_only=True,
        required=False
    )
    images = BusinessImageSerializer(many=True, read_only=True)
    
    class Meta:
        model = Business
        fields = [
            'name', 'description', 'short_description',
            'category_id', 'subcategory_ids',
            'phone_number', 'secondary_phone', 'email', 'website',
            'latitude', 'longitude', 'street_address', 'building_name',
            'district', 'sector', 'cell', 'village', 'province', 'postal_code',
            'opening_hours', 'timezone', 'price_range',
            'services_offered', 'payment_methods',
            'has_parking', 'has_wifi', 'is_wheelchair_accessible',
            'has_delivery', 'accepts_credit_cards',
            'license_number', 'tax_id', 'registration_date',
            'facebook_url', 'twitter_url', 'instagram_url', 'whatsapp_number',
            'languages_spoken', 'images'
        ]
    
    def validate_category_id(self, value):
        """Validate category exists"""
        try:
            BusinessCategory.objects.get(id=value, is_active=True, is_deleted=False)
        except BusinessCategory.DoesNotExist:
            raise serializers.ValidationError("Invalid category ID")
        return value
    
    def validate_subcategory_ids(self, value):
        """Validate subcategories exist"""
        if value:
            existing_ids = BusinessCategory.objects.filter(
                id__in=value,
                is_active=True,
                is_deleted=False
            ).values_list('id', flat=True)
            
            if len(existing_ids) != len(value):
                raise serializers.ValidationError("One or more subcategory IDs are invalid")
        
        return value
    
    def create(self, validated_data):
        """Create new business"""
        category_id = validated_data.pop('category_id')
        subcategory_ids = validated_data.pop('subcategory_ids', [])
        
        # Set owner to current user
        validated_data['owner'] = self.context['request'].user
        validated_data['status'] = 'pending'
        
        # Get category
        category = BusinessCategory.objects.get(id=category_id)
        validated_data['category'] = category
        
        business = Business.objects.create(**validated_data)
        
        # Set subcategories
        if subcategory_ids:
            subcategories = BusinessCategory.objects.filter(id__in=subcategory_ids)
            business.subcategories.set(subcategories)
        
        return business
    
    def update(self, instance, validated_data):
        """Update existing business"""
        category_id = validated_data.pop('category_id', None)
        subcategory_ids = validated_data.pop('subcategory_ids', None)
        
        # Update category if provided
        if category_id:
            category = BusinessCategory.objects.get(id=category_id)
            validated_data['category'] = category
        
        # Update fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        
        # Update subcategories if provided
        if subcategory_ids is not None:
            if subcategory_ids:
                subcategories = BusinessCategory.objects.filter(id__in=subcategory_ids)
                instance.subcategories.set(subcategories)
            else:
                instance.subcategories.clear()
        
        return instance


class BusinessGeoSerializer(GeoFeatureModelSerializer):
    """
    GeoJSON serializer for map display
    """
    class Meta:
        model = Business
        geo_field = 'location'
        fields = [
            'id', 'name', 'slug', 'short_description',
            'category', 'rating_average', 'rating_count',
            'price_range', 'is_verified'
        ]
    
    def to_representation(self, instance):
        """Add location point if coordinates exist"""
        if instance.latitude and instance.longitude:
            instance.location = Point(float(instance.longitude), float(instance.latitude))
        
        return super().to_representation(instance)


class BusinessClaimSerializer(serializers.ModelSerializer):
    """
    Serializer for business claims
    """
    business = BusinessListSerializer(read_only=True)
    claimant = UserBasicSerializer(read_only=True)
    
    class Meta:
        model = BusinessClaim
        fields = [
            'id', 'business', 'claimant', 'claim_method',
            'verification_code', 'documents', 'admin_notes',
            'status', 'approved_at', 'approved_by',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'verification_code', 'admin_notes',
            'approved_at', 'approved_by', 'created_at', 'updated_at'
        ]
