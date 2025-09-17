"""
BusiMap Rwanda - Business Views
Django REST Framework views for business operations
"""

from rest_framework import generics, status, permissions, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Avg, Count, F
from django.utils import timezone
from django.shortcuts import get_object_or_404
from django.contrib.gis.geos import Point
from django.contrib.gis.measure import Distance

from .models import (
    Business, BusinessCategory, BusinessImage, BusinessHours,
    BusinessSpecialHours, BusinessClaim
)
from .review_models import (
    BusinessReview, ReviewHelpfulness, ReviewReport, BusinessResponse
)
from .serializers import (
    BusinessListSerializer, BusinessDetailSerializer, BusinessCreateUpdateSerializer,
    BusinessCategorySerializer, BusinessGeoSerializer, BusinessClaimSerializer
)
from .review_serializers import (
    BusinessReviewListSerializer, BusinessReviewDetailSerializer,
    BusinessReviewCreateSerializer, ReviewHelpfulnessSerializer,
    ReviewReportSerializer, BusinessResponseCreateSerializer
)
from .filters import BusinessFilter, BusinessReviewFilter
from apps.common.permissions import IsOwnerOrReadOnly, IsVerifiedBusiness


class StandardResultsSetPagination(PageNumberPagination):
    """
    Standard pagination for business listings
    """
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class BusinessListView(generics.ListAPIView):
    """
    List businesses with search, filter, and sorting
    """
    serializer_class = BusinessListSerializer
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = BusinessFilter
    search_fields = ['name', 'description', 'services_offered', 'search_keywords']
    ordering_fields = ['name', 'rating_average', 'created_at', 'view_count']
    ordering = ['-rating_average', '-view_count']
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        """Get filtered and optimized queryset"""
        queryset = Business.objects.filter(
            status='active',
            is_deleted=False
        ).select_related('category', 'owner').prefetch_related('images', 'subcategories')
        
        # Location-based filtering
        lat = self.request.query_params.get('latitude')
        lon = self.request.query_params.get('longitude')
        radius = self.request.query_params.get('radius', 10)  # Default 10km
        
        if lat and lon:
            try:
                user_location = Point(float(lon), float(lat), srid=4326)
                queryset = queryset.filter(
                    latitude__isnull=False,
                    longitude__isnull=False
                ).extra(
                    select={
                        'distance': '''
                            6371 * acos(
                                cos(radians(%s)) * cos(radians(latitude)) *
                                cos(radians(longitude) - radians(%s)) +
                                sin(radians(%s)) * sin(radians(latitude))
                            )
                        '''
                    },
                    select_params=[lat, lon, lat]
                ).extra(
                    where=['6371 * acos(cos(radians(%s)) * cos(radians(latitude)) * cos(radians(longitude) - radians(%s)) + sin(radians(%s)) * sin(radians(latitude))) <= %s'],
                    params=[lat, lon, lat, radius]
                ).order_by('distance')
            except (ValueError, TypeError):
                pass
        
        return queryset
    
    def get_serializer_context(self):
        """Add location context for distance calculation"""
        context = super().get_serializer_context()
        lat = self.request.query_params.get('latitude')
        lon = self.request.query_params.get('longitude')
        
        if lat and lon:
            try:
                context['user_latitude'] = float(lat)
                context['user_longitude'] = float(lon)
            except (ValueError, TypeError):
                pass
        
        return context


class BusinessDetailView(generics.RetrieveAPIView):
    """
    Retrieve business details
    """
    serializer_class = BusinessDetailSerializer
    lookup_field = 'slug'
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        """Get optimized queryset"""
        return Business.objects.filter(
            status='active',
            is_deleted=False
        ).select_related(
            'category', 'owner'
        ).prefetch_related(
            'subcategories', 'managers', 'images', 'detailed_hours'
        )
    
    def retrieve(self, request, *args, **kwargs):
        """Increment view count and return business details"""
        instance = self.get_object()
        
        # Increment view count
        instance.increment_view_count()
        
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
    
    def get_serializer_context(self):
        """Add location context for distance calculation"""
        context = super().get_serializer_context()
        lat = self.request.query_params.get('latitude')
        lon = self.request.query_params.get('longitude')
        
        if lat and lon:
            try:
                context['user_latitude'] = float(lat)
                context['user_longitude'] = float(lon)
            except (ValueError, TypeError):
                pass
        
        return context


class BusinessCreateView(generics.CreateAPIView):
    """
    Create new business
    """
    serializer_class = BusinessCreateUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        """Set additional fields on creation"""
        serializer.save(
            owner=self.request.user,
            status='pending'  # Requires admin approval
        )


class BusinessUpdateView(generics.UpdateAPIView):
    """
    Update business information
    """
    serializer_class = BusinessCreateUpdateSerializer
    lookup_field = 'slug'
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    
    def get_queryset(self):
        """Filter to user's businesses"""
        user = self.request.user
        return Business.objects.filter(
            Q(owner=user) | Q(managers=user),
            is_deleted=False
        ).distinct()


class BusinessCategoryListView(generics.ListAPIView):
    """
    List business categories
    """
    serializer_class = BusinessCategorySerializer
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        """Get active categories with hierarchy"""
        return BusinessCategory.objects.filter(
            is_active=True,
            is_deleted=False,
            parent__isnull=True  # Top-level categories only
        ).prefetch_related('subcategories').order_by('display_order', 'name')


class BusinessSearchView(generics.ListAPIView):
    """
    Advanced business search with AI-powered features
    """
    serializer_class = BusinessListSerializer
    pagination_class = StandardResultsSetPagination
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        """Intelligent search with multiple factors"""
        query = self.request.query_params.get('q', '')
        category = self.request.query_params.get('category')
        lat = self.request.query_params.get('latitude')
        lon = self.request.query_params.get('longitude')
        radius = float(self.request.query_params.get('radius', 10))
        
        queryset = Business.objects.filter(
            status='active',
            is_deleted=False
        ).select_related('category').prefetch_related('images')
        
        # Text search
        if query:
            queryset = queryset.filter(
                Q(name__icontains=query) |
                Q(description__icontains=query) |
                Q(services_offered__icontains=query) |
                Q(search_keywords__icontains=query) |
                Q(category__name__icontains=query)
            )
        
        # Category filter
        if category:
            queryset = queryset.filter(
                Q(category__slug=category) |
                Q(subcategories__slug=category)
            ).distinct()
        
        # Location filter
        if lat and lon:
            try:
                queryset = queryset.filter(
                    latitude__isnull=False,
                    longitude__isnull=False
                ).extra(
                    select={
                        'distance': '''
                            6371 * acos(
                                cos(radians(%s)) * cos(radians(latitude)) *
                                cos(radians(longitude) - radians(%s)) +
                                sin(radians(%s)) * sin(radians(latitude))
                            )
                        '''
                    },
                    select_params=[lat, lon, lat]
                ).extra(
                    where=['6371 * acos(cos(radians(%s)) * cos(radians(latitude)) * cos(radians(longitude) - radians(%s)) + sin(radians(%s)) * sin(radians(latitude))) <= %s'],
                    params=[lat, lon, lat, radius]
                ).order_by('distance')
            except (ValueError, TypeError):
                pass
        
        # Boost verified businesses and popular ones
        return queryset.annotate(
            popularity_score=F('rating_average') * F('rating_count') + F('view_count') / 100
        ).order_by('-is_verified', '-popularity_score')


class BusinessReviewListView(generics.ListCreateAPIView):
    """
    List and create business reviews
    """
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_class = BusinessReviewFilter
    ordering_fields = ['created_at', 'rating', 'helpful_count']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action"""
        if self.request.method == 'POST':
            return BusinessReviewCreateSerializer
        return BusinessReviewListSerializer
    
    def get_permissions(self):
        """Set permissions based on action"""
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]
    
    def get_queryset(self):
        """Get reviews for business"""
        business_slug = self.kwargs.get('business_slug')
        business = get_object_or_404(Business, slug=business_slug)
        
        return BusinessReview.objects.filter(
            business=business,
            status='active',
            is_deleted=False
        ).select_related('reviewer', 'business_response__responder').prefetch_related('images')
    
    def perform_create(self, serializer):
        """Set business and reviewer"""
        business_slug = self.kwargs.get('business_slug')
        business = get_object_or_404(Business, slug=business_slug)
        serializer.save(business=business, reviewer=self.request.user)


class BusinessReviewDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, or delete business review
    """
    serializer_class = BusinessReviewDetailSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    
    def get_queryset(self):
        """Get review for business"""
        business_slug = self.kwargs.get('business_slug')
        business = get_object_or_404(Business, slug=business_slug)
        
        return BusinessReview.objects.filter(
            business=business,
            is_deleted=False
        ).select_related('reviewer', 'business_response__responder').prefetch_related('images')


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def review_helpfulness_vote(request, business_slug, review_id):
    """
    Vote on review helpfulness
    """
    business = get_object_or_404(Business, slug=business_slug)
    review = get_object_or_404(BusinessReview, id=review_id, business=business)
    
    serializer = ReviewHelpfulnessSerializer(
        data=request.data,
        context={'request': request, 'review': review}
    )
    
    if serializer.is_valid():
        serializer.save()
        return Response({'message': 'Vote recorded successfully'})
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def report_review(request, business_slug, review_id):
    """
    Report inappropriate review
    """
    business = get_object_or_404(Business, slug=business_slug)
    review = get_object_or_404(BusinessReview, id=review_id, business=business)
    
    serializer = ReviewReportSerializer(
        data=request.data,
        context={'request': request, 'review': review}
    )
    
    if serializer.is_valid():
        serializer.save()
        return Response({'message': 'Review reported successfully'})
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def respond_to_review(request, business_slug, review_id):
    """
    Business owner response to review
    """
    business = get_object_or_404(Business, slug=business_slug)
    review = get_object_or_404(BusinessReview, id=review_id, business=business)
    
    # Check permissions
    if not (business.owner == request.user or request.user in business.managers.all()):
        return Response(
            {'error': 'You do not have permission to respond to this review'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    serializer = BusinessResponseCreateSerializer(
        data=request.data,
        context={'request': request, 'review': review}
    )
    
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def claim_business(request, business_slug):
    """
    Claim business ownership
    """
    business = get_object_or_404(Business, slug=business_slug)
    
    # Check if already claimed
    if business.is_verified and business.owner != request.user:
        return Response(
            {'error': 'Business is already claimed and verified'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Check if user already has pending claim
    existing_claim = BusinessClaim.objects.filter(
        business=business,
        claimant=request.user,
        status__in=['pending', 'draft']
    ).first()
    
    if existing_claim:
        return Response(
            {'error': 'You already have a pending claim for this business'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    serializer = BusinessClaimSerializer(data=request.data)
    if serializer.is_valid():
        claim = serializer.save(
            business=business,
            claimant=request.user,
            status='pending'
        )
        return Response(BusinessClaimSerializer(claim).data, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def business_analytics(request, business_slug):
    """
    Get business analytics and statistics
    """
    business = get_object_or_404(Business, slug=business_slug)
    
    # Basic statistics
    reviews = business.reviews.filter(status='active', is_deleted=False)
    total_reviews = reviews.count()
    
    if total_reviews == 0:
        return Response({
            'total_reviews': 0,
            'average_rating': 0.0,
            'rating_distribution': {'1': 0, '2': 0, '3': 0, '4': 0, '5': 0},
            'monthly_stats': [],
            'response_rate': 0.0
        })
    
    # Rating distribution
    rating_distribution = {}
    for i in range(1, 6):
        count = reviews.filter(rating=i).count()
        rating_distribution[str(i)] = {
            'count': count,
            'percentage': round((count / total_reviews) * 100, 1)
        }
    
    # Monthly statistics
    from django.db.models import TruncMonth
    monthly_stats = reviews.annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(
        count=Count('id'),
        avg_rating=Avg('rating')
    ).order_by('month')
    
    # Response rate
    responded_reviews = reviews.filter(business_response__isnull=False).count()
    response_rate = (responded_reviews / total_reviews) * 100 if total_reviews > 0 else 0
    
    return Response({
        'total_reviews': total_reviews,
        'average_rating': float(business.rating_average),
        'rating_distribution': rating_distribution,
        'monthly_stats': list(monthly_stats),
        'response_rate': round(response_rate, 1),
        'total_views': business.total_views,
        'monthly_views': business.monthly_views,
        'total_calls': business.total_calls,
        'total_directions': business.total_directions
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def increment_business_action(request, business_slug):
    """
    Increment business action counters (calls, directions)
    """
    business = get_object_or_404(Business, slug=business_slug)
    action = request.data.get('action')
    
    if action == 'call':
        business.increment_call_count()
        return Response({'message': 'Call count incremented'})
    elif action == 'directions':
        business.increment_directions_count()
        return Response({'message': 'Directions count incremented'})
    else:
        return Response(
            {'error': 'Invalid action. Use "call" or "directions"'},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def nearby_businesses(request):
    """
    Find businesses near a location
    """
    lat = request.query_params.get('latitude')
    lon = request.query_params.get('longitude')
    radius = float(request.query_params.get('radius', 5))  # Default 5km
    category = request.query_params.get('category')
    
    if not lat or not lon:
        return Response(
            {'error': 'Latitude and longitude are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        lat = float(lat)
        lon = float(lon)
    except ValueError:
        return Response(
            {'error': 'Invalid latitude or longitude'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    queryset = Business.objects.filter(
        status='active',
        is_deleted=False,
        latitude__isnull=False,
        longitude__isnull=False
    ).select_related('category').prefetch_related('images')
    
    # Category filter
    if category:
        queryset = queryset.filter(category__slug=category)
    
    # Distance filter
    queryset = queryset.extra(
        select={
            'distance': '''
                6371 * acos(
                    cos(radians(%s)) * cos(radians(latitude)) *
                    cos(radians(longitude) - radians(%s)) +
                    sin(radians(%s)) * sin(radians(latitude))
                )
            '''
        },
        select_params=[lat, lon, lat]
    ).extra(
        where=['6371 * acos(cos(radians(%s)) * cos(radians(latitude)) * cos(radians(longitude) - radians(%s)) + sin(radians(%s)) * sin(radians(latitude))) <= %s'],
        params=[lat, lon, lat, radius]
    ).order_by('distance')[:50]  # Limit to 50 results
    
    serializer = BusinessListSerializer(
        queryset,
        many=True,
        context={
            'request': request,
            'user_latitude': lat,
            'user_longitude': lon
        }
    )
    
    return Response(serializer.data)
