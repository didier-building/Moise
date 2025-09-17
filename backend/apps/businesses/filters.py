"""
BusiMap Rwanda - Business Filters
Django Filter classes for business filtering
"""

import django_filters
from django.db.models import Q
from .models import Business, BusinessCategory
from .review_models import BusinessReview


class BusinessFilter(django_filters.FilterSet):
    """
    Filter for businesses with advanced options
    """
    # Category filters
    category = django_filters.ModelChoiceFilter(
        queryset=BusinessCategory.objects.filter(is_active=True, is_deleted=False),
        field_name='category'
    )
    category_slug = django_filters.CharFilter(
        field_name='category__slug',
        lookup_expr='iexact'
    )
    subcategory = django_filters.ModelMultipleChoiceFilter(
        queryset=BusinessCategory.objects.filter(is_active=True, is_deleted=False),
        field_name='subcategories'
    )
    
    # Location filters
    province = django_filters.ChoiceFilter(
        choices=Business._meta.get_field('province').choices,
        field_name='province'
    )
    district = django_filters.CharFilter(
        field_name='district',
        lookup_expr='icontains'
    )
    sector = django_filters.CharFilter(
        field_name='sector',
        lookup_expr='icontains'
    )
    
    # Rating and verification filters
    min_rating = django_filters.NumberFilter(
        field_name='rating_average',
        lookup_expr='gte'
    )
    max_rating = django_filters.NumberFilter(
        field_name='rating_average',
        lookup_expr='lte'
    )
    is_verified = django_filters.BooleanFilter(
        field_name='is_verified'
    )
    
    # Price range filter
    price_range = django_filters.MultipleChoiceFilter(
        choices=Business._meta.get_field('price_range').choices,
        field_name='price_range'
    )
    
    # Features filters
    has_parking = django_filters.BooleanFilter()
    has_wifi = django_filters.BooleanFilter()
    has_delivery = django_filters.BooleanFilter()
    accepts_credit_cards = django_filters.BooleanFilter()
    is_wheelchair_accessible = django_filters.BooleanFilter()
    
    # Text search
    search = django_filters.CharFilter(method='filter_search')
    
    # Services filter
    services = django_filters.CharFilter(method='filter_services')
    
    # Payment methods filter
    payment_methods = django_filters.CharFilter(method='filter_payment_methods')
    
    # Languages filter
    languages = django_filters.CharFilter(method='filter_languages')
    
    # Open now filter
    open_now = django_filters.BooleanFilter(method='filter_open_now')
    
    class Meta:
        model = Business
        fields = []
    
    def filter_search(self, queryset, name, value):
        """Search across multiple fields"""
        if not value:
            return queryset
        
        return queryset.filter(
            Q(name__icontains=value) |
            Q(description__icontains=value) |
            Q(short_description__icontains=value) |
            Q(services_offered__icontains=value) |
            Q(search_keywords__overlap=[value]) |
            Q(category__name__icontains=value) |
            Q(subcategories__name__icontains=value)
        ).distinct()
    
    def filter_services(self, queryset, name, value):
        """Filter by services offered"""
        if not value:
            return queryset
        
        services_list = [s.strip() for s in value.split(',')]
        return queryset.filter(
            services_offered__overlap=services_list
        )
    
    def filter_payment_methods(self, queryset, name, value):
        """Filter by payment methods"""
        if not value:
            return queryset
        
        methods_list = [m.strip() for m in value.split(',')]
        return queryset.filter(
            payment_methods__overlap=methods_list
        )
    
    def filter_languages(self, queryset, name, value):
        """Filter by languages spoken"""
        if not value:
            return queryset
        
        languages_list = [l.strip() for l in value.split(',')]
        return queryset.filter(
            languages_spoken__overlap=languages_list
        )
    
    def filter_open_now(self, queryset, name, value):
        """Filter businesses that are open now"""
        if not value:
            return queryset
        
        from django.utils import timezone
        import json
        
        now = timezone.now()
        current_day = now.strftime('%A').lower()
        current_time = now.time()
        
        # This is a simplified filter - in production you'd want more sophisticated logic
        open_businesses = []
        for business in queryset:
            if business.is_open_now():
                open_businesses.append(business.id)
        
        return queryset.filter(id__in=open_businesses)


class BusinessReviewFilter(django_filters.FilterSet):
    """
    Filter for business reviews
    """
    # Rating filters
    rating = django_filters.NumberFilter()
    min_rating = django_filters.NumberFilter(
        field_name='rating',
        lookup_expr='gte'
    )
    max_rating = django_filters.NumberFilter(
        field_name='rating',
        lookup_expr='lte'
    )
    
    # Date filters
    date_from = django_filters.DateFilter(
        field_name='created_at',
        lookup_expr='gte'
    )
    date_to = django_filters.DateFilter(
        field_name='created_at',
        lookup_expr='lte'
    )
    
    # Visit type filter
    visit_type = django_filters.ChoiceFilter(
        choices=BusinessReview._meta.get_field('visit_type').choices
    )
    
    # Recommendation filter
    recommended = django_filters.BooleanFilter()
    
    # Language filter
    language = django_filters.ChoiceFilter(
        choices=BusinessReview._meta.get_field('language').choices
    )
    
    # Featured reviews
    is_featured = django_filters.BooleanFilter()
    
    # Reviews with responses
    has_response = django_filters.BooleanFilter(method='filter_has_response')
    
    # Reviews with images
    has_images = django_filters.BooleanFilter(method='filter_has_images')
    
    # Helpfulness filter
    min_helpful_count = django_filters.NumberFilter(
        field_name='helpful_count',
        lookup_expr='gte'
    )
    
    class Meta:
        model = BusinessReview
        fields = []
    
    def filter_has_response(self, queryset, name, value):
        """Filter reviews that have business responses"""
        if value:
            return queryset.filter(business_response__isnull=False)
        else:
            return queryset.filter(business_response__isnull=True)
    
    def filter_has_images(self, queryset, name, value):
        """Filter reviews that have images"""
        if value:
            return queryset.filter(images__isnull=False).distinct()
        else:
            return queryset.filter(images__isnull=True)


class BusinessCategoryFilter(django_filters.FilterSet):
    """
    Filter for business categories
    """
    parent = django_filters.ModelChoiceFilter(
        queryset=BusinessCategory.objects.filter(is_active=True, is_deleted=False)
    )
    is_top_level = django_filters.BooleanFilter(method='filter_top_level')
    has_businesses = django_filters.BooleanFilter(method='filter_has_businesses')
    
    class Meta:
        model = BusinessCategory
        fields = ['is_active']
    
    def filter_top_level(self, queryset, name, value):
        """Filter top-level categories (no parent)"""
        if value:
            return queryset.filter(parent__isnull=True)
        else:
            return queryset.filter(parent__isnull=False)
    
    def filter_has_businesses(self, queryset, name, value):
        """Filter categories that have businesses"""
        if value:
            return queryset.filter(businesses__isnull=False).distinct()
        else:
            return queryset.filter(businesses__isnull=True)


class LocationBasedFilter(django_filters.FilterSet):
    """
    Location-based filtering for businesses
    """
    latitude = django_filters.NumberFilter()
    longitude = django_filters.NumberFilter()
    radius = django_filters.NumberFilter()  # in kilometers
    
    def filter_by_location(self, queryset, latitude, longitude, radius=10):
        """Filter businesses within radius of coordinates"""
        if not latitude or not longitude:
            return queryset
        
        return queryset.filter(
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
            select_params=[latitude, longitude, latitude]
        ).extra(
            where=['6371 * acos(cos(radians(%s)) * cos(radians(latitude)) * cos(radians(longitude) - radians(%s)) + sin(radians(%s)) * sin(radians(latitude))) <= %s'],
            params=[latitude, longitude, latitude, radius]
        ).order_by('distance')


class BusinessSearchFilter(django_filters.FilterSet):
    """
    Advanced search filter combining multiple criteria
    """
    q = django_filters.CharFilter(method='filter_search')
    intent = django_filters.CharFilter(method='filter_by_intent')
    mood = django_filters.CharFilter(method='filter_by_mood')
    occasion = django_filters.CharFilter(method='filter_by_occasion')
    
    class Meta:
        model = Business
        fields = []
    
    def filter_search(self, queryset, name, value):
        """Multi-field search with relevance scoring"""
        if not value:
            return queryset
        
        # Split search terms
        terms = [term.strip() for term in value.split() if term.strip()]
        
        q_objects = Q()
        for term in terms:
            q_objects |= (
                Q(name__icontains=term) |
                Q(description__icontains=term) |
                Q(services_offered__icontains=term) |
                Q(search_keywords__overlap=[term]) |
                Q(category__name__icontains=term) |
                Q(category__kinyarwanda_name__icontains=term) |
                Q(category__french_name__icontains=term)
            )
        
        return queryset.filter(q_objects).distinct()
    
    def filter_by_intent(self, queryset, name, value):
        """Filter based on user intent (from AI analysis)"""
        intent_mapping = {
            'dining': ['restaurant', 'cafe', 'food'],
            'shopping': ['shop', 'store', 'market'],
            'services': ['service', 'repair', 'professional'],
            'entertainment': ['entertainment', 'fun', 'recreation'],
            'health': ['health', 'medical', 'pharmacy'],
            'education': ['school', 'education', 'training'],
        }
        
        if value in intent_mapping:
            categories = intent_mapping[value]
            return queryset.filter(
                Q(category__name__icontains=categories[0]) |
                Q(services_offered__icontains=categories[0])
            )
        
        return queryset
    
    def filter_by_mood(self, queryset, name, value):
        """Filter based on user mood/preference"""
        mood_mapping = {
            'casual': {'price_range__in': ['1', '2']},
            'upscale': {'price_range__in': ['3', '4']},
            'quick': {'has_delivery': True},
            'social': {'category__name__icontains': 'restaurant'},
        }
        
        if value in mood_mapping:
            return queryset.filter(**mood_mapping[value])
        
        return queryset
    
    def filter_by_occasion(self, queryset, name, value):
        """Filter based on occasion"""
        occasion_mapping = {
            'date': {'price_range__in': ['2', '3', '4'], 'category__name__icontains': 'restaurant'},
            'business': {'has_wifi': True, 'category__name__icontains': 'cafe'},
            'family': {'is_wheelchair_accessible': True},
            'celebration': {'price_range__in': ['3', '4']},
        }
        
        if value in occasion_mapping:
            return queryset.filter(**occasion_mapping[value])
        
        return queryset
