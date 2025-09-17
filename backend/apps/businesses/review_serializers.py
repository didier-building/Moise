"""
BusiMap Rwanda - Review Serializers
Django REST Framework serializers for review data
"""

from rest_framework import serializers
from django.db.models import Avg, Count, Q
from .review_models import (
    BusinessReview, ReviewImage, BusinessResponse,
    ReviewHelpfulness, ReviewReport, ReviewTemplate
)
from apps.users.serializers import UserBasicSerializer


class ReviewImageSerializer(serializers.ModelSerializer):
    """
    Serializer for review images
    """
    image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = ReviewImage
        fields = [
            'id', 'image', 'image_url', 'caption', 'display_order'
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


class BusinessResponseSerializer(serializers.ModelSerializer):
    """
    Serializer for business responses to reviews
    """
    responder = UserBasicSerializer(read_only=True)
    
    class Meta:
        model = BusinessResponse
        fields = [
            'id', 'content', 'language', 'responder',
            'status', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'responder', 'created_at', 'updated_at']


class BusinessReviewListSerializer(serializers.ModelSerializer):
    """
    Simplified serializer for review listings
    """
    reviewer = UserBasicSerializer(read_only=True)
    business_response = BusinessResponseSerializer(read_only=True)
    images = ReviewImageSerializer(many=True, read_only=True)
    helpfulness_score = serializers.SerializerMethodField()
    user_helpfulness_vote = serializers.SerializerMethodField()
    
    class Meta:
        model = BusinessReview
        fields = [
            'id', 'rating', 'title', 'content', 'reviewer',
            'service_rating', 'value_rating', 'cleanliness_rating', 'location_rating',
            'visit_date', 'visit_type', 'recommended', 'language',
            'helpful_count', 'not_helpful_count', 'is_featured',
            'business_response', 'images', 'helpfulness_score',
            'user_helpfulness_vote', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'reviewer', 'helpful_count', 'not_helpful_count',
            'helpfulness_score', 'user_helpfulness_vote',
            'created_at', 'updated_at'
        ]
    
    def get_helpfulness_score(self, obj):
        """Calculate helpfulness score"""
        total_votes = obj.helpful_count + obj.not_helpful_count
        if total_votes == 0:
            return 0
        return round((obj.helpful_count / total_votes) * 100, 1)
    
    def get_user_helpfulness_vote(self, obj):
        """Get current user's helpfulness vote"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            vote = obj.helpfulness_votes.filter(user=request.user).first()
            if vote:
                return vote.is_helpful
        return None


class BusinessReviewDetailSerializer(serializers.ModelSerializer):
    """
    Detailed serializer for review details
    """
    reviewer = UserBasicSerializer(read_only=True)
    business_response = BusinessResponseSerializer(read_only=True)
    images = ReviewImageSerializer(many=True, read_only=True)
    helpfulness_score = serializers.SerializerMethodField()
    user_helpfulness_vote = serializers.SerializerMethodField()
    can_respond = serializers.SerializerMethodField()
    
    class Meta:
        model = BusinessReview
        fields = [
            'id', 'rating', 'title', 'content', 'reviewer',
            'service_rating', 'value_rating', 'cleanliness_rating', 'location_rating',
            'visit_date', 'visit_type', 'recommended', 'language',
            'helpful_count', 'not_helpful_count', 'reported_count',
            'is_featured', 'verification_status', 'verified_at',
            'business_response', 'images', 'helpfulness_score',
            'user_helpfulness_vote', 'can_respond',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'reviewer', 'helpful_count', 'not_helpful_count',
            'reported_count', 'verification_status', 'verified_at',
            'helpfulness_score', 'user_helpfulness_vote', 'can_respond',
            'created_at', 'updated_at'
        ]
    
    def get_helpfulness_score(self, obj):
        """Calculate helpfulness score"""
        total_votes = obj.helpful_count + obj.not_helpful_count
        if total_votes == 0:
            return 0
        return round((obj.helpful_count / total_votes) * 100, 1)
    
    def get_user_helpfulness_vote(self, obj):
        """Get current user's helpfulness vote"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            vote = obj.helpfulness_votes.filter(user=request.user).first()
            if vote:
                return vote.is_helpful
        return None
    
    def get_can_respond(self, obj):
        """Check if current user can respond to this review"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            # Check if user is business owner or manager
            business = obj.business
            return (business.owner == request.user or 
                   request.user in business.managers.all())
        return False


class BusinessReviewCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating reviews
    """
    business_id = serializers.UUIDField(write_only=True)
    
    class Meta:
        model = BusinessReview
        fields = [
            'business_id', 'rating', 'title', 'content',
            'service_rating', 'value_rating', 'cleanliness_rating', 'location_rating',
            'visit_date', 'visit_type', 'recommended', 'language'
        ]
    
    def validate_rating(self, value):
        """Validate rating is between 1 and 5"""
        if not 1 <= value <= 5:
            raise serializers.ValidationError("Rating must be between 1 and 5")
        return value
    
    def validate_business_id(self, value):
        """Validate business exists"""
        from .models import Business
        try:
            business = Business.objects.get(
                id=value,
                status='active',
                is_deleted=False
            )
        except Business.DoesNotExist:
            raise serializers.ValidationError("Business not found")
        return value
    
    def validate(self, data):
        """Validate user hasn't already reviewed this business"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            business_id = data.get('business_id')
            existing_review = BusinessReview.objects.filter(
                business_id=business_id,
                reviewer=request.user,
                is_deleted=False
            ).first()
            
            if existing_review:
                raise serializers.ValidationError(
                    "You have already reviewed this business"
                )
        
        return data
    
    def create(self, validated_data):
        """Create new review"""
        from .models import Business
        
        business_id = validated_data.pop('business_id')
        business = Business.objects.get(id=business_id)
        
        # Set reviewer to current user
        validated_data['reviewer'] = self.context['request'].user
        validated_data['business'] = business
        validated_data['status'] = 'pending'  # Reviews require moderation
        
        return BusinessReview.objects.create(**validated_data)


class ReviewHelpfulnessSerializer(serializers.ModelSerializer):
    """
    Serializer for review helpfulness votes
    """
    class Meta:
        model = ReviewHelpfulness
        fields = ['is_helpful']
    
    def create(self, validated_data):
        """Create or update helpfulness vote"""
        request = self.context.get('request')
        review = self.context.get('review')
        
        vote, created = ReviewHelpfulness.objects.update_or_create(
            review=review,
            user=request.user,
            defaults={'is_helpful': validated_data['is_helpful']}
        )
        
        return vote


class ReviewReportSerializer(serializers.ModelSerializer):
    """
    Serializer for reporting reviews
    """
    reporter = UserBasicSerializer(read_only=True)
    
    class Meta:
        model = ReviewReport
        fields = [
            'id', 'reason', 'description', 'reporter',
            'status', 'created_at'
        ]
        read_only_fields = ['id', 'reporter', 'status', 'created_at']
    
    def create(self, validated_data):
        """Create review report"""
        request = self.context.get('request')
        review = self.context.get('review')
        
        # Check if user has already reported this review
        existing_report = ReviewReport.objects.filter(
            review=review,
            reporter=request.user
        ).first()
        
        if existing_report:
            raise serializers.ValidationError(
                "You have already reported this review"
            )
        
        validated_data['reporter'] = request.user
        validated_data['review'] = review
        validated_data['status'] = 'pending'
        
        return ReviewReport.objects.create(**validated_data)


class BusinessResponseCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating business responses
    """
    class Meta:
        model = BusinessResponse
        fields = ['content', 'language']
    
    def validate(self, data):
        """Validate business can respond"""
        request = self.context.get('request')
        review = self.context.get('review')
        
        # Check if user can respond to this review
        business = review.business
        if not (business.owner == request.user or 
                request.user in business.managers.all()):
            raise serializers.ValidationError(
                "You don't have permission to respond to this review"
            )
        
        # Check if response already exists
        if hasattr(review, 'business_response') and review.business_response:
            raise serializers.ValidationError(
                "A response already exists for this review"
            )
        
        return data
    
    def create(self, validated_data):
        """Create business response"""
        request = self.context.get('request')
        review = self.context.get('review')
        
        validated_data['review'] = review
        validated_data['responder'] = request.user
        validated_data['status'] = 'active'
        
        return BusinessResponse.objects.create(**validated_data)


class ReviewTemplateSerializer(serializers.ModelSerializer):
    """
    Serializer for review response templates
    """
    class Meta:
        model = ReviewTemplate
        fields = [
            'id', 'title', 'content', 'category', 'language',
            'usage_count'
        ]
        read_only_fields = ['id', 'usage_count']


class ReviewAnalyticsSerializer(serializers.Serializer):
    """
    Serializer for review analytics data
    """
    period = serializers.CharField()
    total_reviews = serializers.IntegerField()
    average_rating = serializers.DecimalField(max_digits=3, decimal_places=2)
    rating_distribution = serializers.DictField()
    response_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    sentiment_analysis = serializers.DictField()
    top_keywords = serializers.ListField(child=serializers.CharField())
    
    def to_representation(self, instance):
        """Custom representation for analytics data"""
        return {
            'period': instance.get('period'),
            'total_reviews': instance.get('total_reviews', 0),
            'average_rating': instance.get('average_rating', 0.0),
            'rating_distribution': instance.get('rating_distribution', {}),
            'response_rate': instance.get('response_rate', 0.0),
            'sentiment_analysis': instance.get('sentiment_analysis', {}),
            'top_keywords': instance.get('top_keywords', []),
            'trends': instance.get('trends', {}),
            'comparison': instance.get('comparison', {}),
        }


class BusinessReviewStatsSerializer(serializers.Serializer):
    """
    Serializer for business review statistics
    """
    total_reviews = serializers.IntegerField()
    average_rating = serializers.DecimalField(max_digits=3, decimal_places=2)
    rating_distribution = serializers.DictField()
    recent_reviews_count = serializers.IntegerField()
    response_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    recommendation_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    
    def to_representation(self, instance):
        """Custom representation for review stats"""
        return {
            'overview': {
                'total_reviews': instance.get('total_reviews', 0),
                'average_rating': instance.get('average_rating', 0.0),
                'recommendation_rate': instance.get('recommendation_rate', 0.0),
                'response_rate': instance.get('response_rate', 0.0),
            },
            'rating_distribution': instance.get('rating_distribution', {}),
            'recent_activity': {
                'last_30_days': instance.get('recent_reviews_count', 0),
                'trending_score': instance.get('trending_score', 0.0),
            },
            'detailed_ratings': instance.get('detailed_ratings', {}),
        }
