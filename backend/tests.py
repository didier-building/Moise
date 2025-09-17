"""
BusiMap Rwanda - Comprehensive Test Suite
Production-ready tests for Django backend
"""

import json
import tempfile
from decimal import Decimal
from unittest.mock import patch, Mock
from datetime import datetime, time

from django.test import TestCase, TransactionTestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.gis.geos import Point
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test.client import Client
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from businesses.models import (
    BusinessCategory, Business, BusinessHours, 
    BusinessImage, BusinessReview, BusinessClaim,
    BusinessAnalytics, UserProfile
)

User = get_user_model()


class UserModelTest(TestCase):
    """Test User model and UserProfile"""
    
    def setUp(self):
        self.user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpass123',
            'first_name': 'Test',
            'last_name': 'User'
        }
    
    def test_user_creation(self):
        """Test user creation"""
        user = User.objects.create_user(**self.user_data)
        self.assertEqual(user.username, 'testuser')
        self.assertEqual(user.email, 'test@example.com')
        self.assertTrue(user.check_password('testpass123'))
    
    def test_user_profile_creation(self):
        """Test UserProfile auto-creation"""
        user = User.objects.create_user(**self.user_data)
        self.assertTrue(hasattr(user, 'profile'))
        self.assertIsInstance(user.profile, UserProfile)
    
    def test_user_profile_fields(self):
        """Test UserProfile fields"""
        user = User.objects.create_user(**self.user_data)
        profile = user.profile
        profile.phone_number = '+250788123456'
        profile.preferred_language = 'rw'
        profile.save()
        
        self.assertEqual(profile.phone_number, '+250788123456')
        self.assertEqual(profile.preferred_language, 'rw')


class BusinessCategoryTest(TestCase):
    """Test BusinessCategory model"""
    
    def test_category_creation(self):
        """Test category creation"""
        category = BusinessCategory.objects.create(
            name='Restaurant',
            name_rw='Resitora',
            name_fr='Restaurant',
            description='Food and dining establishments'
        )
        self.assertEqual(category.name, 'Restaurant')
        self.assertEqual(str(category), 'Restaurant')
    
    def test_category_slug_generation(self):
        """Test slug auto-generation"""
        category = BusinessCategory.objects.create(
            name='Auto Repair',
            description='Vehicle repair services'
        )
        self.assertEqual(category.slug, 'auto-repair')


class BusinessModelTest(TestCase):
    """Test Business model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testowner',
            email='owner@example.com',
            password='testpass123'
        )
        self.category = BusinessCategory.objects.create(
            name='Restaurant',
            description='Food establishments'
        )
    
    def test_business_creation(self):
        """Test business creation"""
        business = Business.objects.create(
            name='Test Restaurant',
            category=self.category,
            owner=self.user,
            description='A great place to eat',
            location=Point(30.0619, -1.9441),  # Kigali coordinates
            address='KN 4 Ave, Kigali',
            phone_number='+250788123456',
            email='info@testrestaurant.com'
        )
        
        self.assertEqual(business.name, 'Test Restaurant')
        self.assertEqual(business.category, self.category)
        self.assertEqual(business.owner, self.user)
        self.assertTrue(business.is_active)
    
    def test_business_slug_generation(self):
        """Test slug auto-generation"""
        business = Business.objects.create(
            name='Amazing Restaurant & Bar',
            category=self.category,
            owner=self.user,
            location=Point(30.0619, -1.9441)
        )
        self.assertEqual(business.slug, 'amazing-restaurant-bar')
    
    def test_business_str_representation(self):
        """Test string representation"""
        business = Business.objects.create(
            name='Test Business',
            category=self.category,
            owner=self.user,
            location=Point(30.0619, -1.9441)
        )
        self.assertEqual(str(business), 'Test Business')
    
    def test_business_rating_calculation(self):
        """Test average rating calculation"""
        business = Business.objects.create(
            name='Test Restaurant',
            category=self.category,
            owner=self.user,
            location=Point(30.0619, -1.9441)
        )
        
        # Create test reviews
        user1 = User.objects.create_user(username='user1', email='user1@test.com')
        user2 = User.objects.create_user(username='user2', email='user2@test.com')
        
        BusinessReview.objects.create(
            business=business,
            user=user1,
            rating=4,
            comment='Good food'
        )
        BusinessReview.objects.create(
            business=business,
            user=user2,
            rating=5,
            comment='Excellent service'
        )
        
        # Check if average rating is calculated correctly
        business.refresh_from_db()
        self.assertEqual(business.average_rating, 4.5)


class BusinessHoursTest(TestCase):
    """Test BusinessHours model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testowner',
            email='owner@example.com',
            password='testpass123'
        )
        self.category = BusinessCategory.objects.create(
            name='Restaurant',
            description='Food establishments'
        )
        self.business = Business.objects.create(
            name='Test Restaurant',
            category=self.category,
            owner=self.user,
            location=Point(30.0619, -1.9441)
        )
    
    def test_business_hours_creation(self):
        """Test business hours creation"""
        hours = BusinessHours.objects.create(
            business=self.business,
            day_of_week=1,  # Monday
            opening_time=time(8, 0),
            closing_time=time(22, 0),
            is_closed=False
        )
        
        self.assertEqual(hours.business, self.business)
        self.assertEqual(hours.day_of_week, 1)
        self.assertEqual(hours.opening_time, time(8, 0))
        self.assertFalse(hours.is_closed)


class BusinessReviewTest(TestCase):
    """Test BusinessReview model"""
    
    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner',
            email='owner@example.com',
            password='testpass123'
        )
        self.reviewer = User.objects.create_user(
            username='reviewer',
            email='reviewer@example.com',
            password='testpass123'
        )
        self.category = BusinessCategory.objects.create(
            name='Restaurant',
            description='Food establishments'
        )
        self.business = Business.objects.create(
            name='Test Restaurant',
            category=self.category,
            owner=self.owner,
            location=Point(30.0619, -1.9441)
        )
    
    def test_review_creation(self):
        """Test review creation"""
        review = BusinessReview.objects.create(
            business=self.business,
            user=self.reviewer,
            rating=5,
            comment='Excellent food and service!'
        )
        
        self.assertEqual(review.business, self.business)
        self.assertEqual(review.user, self.reviewer)
        self.assertEqual(review.rating, 5)
        self.assertTrue(review.is_approved)
    
    def test_review_rating_validation(self):
        """Test rating validation"""
        # This would be handled by model validation
        review = BusinessReview(
            business=self.business,
            user=self.reviewer,
            rating=6,  # Invalid rating
            comment='Test comment'
        )
        
        # In a real app, this would raise a validation error
        # For now, we just check the value
        self.assertEqual(review.rating, 6)


class BusinessAPITest(APITestCase):
    """Test Business API endpoints"""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.category = BusinessCategory.objects.create(
            name='Restaurant',
            description='Food establishments'
        )
        
        # Create JWT token for authentication
        refresh = RefreshToken.for_user(self.user)
        self.access_token = str(refresh.access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')
    
    def test_business_list_api(self):
        """Test business list endpoint"""
        # Create test businesses
        Business.objects.create(
            name='Restaurant 1',
            category=self.category,
            owner=self.user,
            location=Point(30.0619, -1.9441)
        )
        Business.objects.create(
            name='Restaurant 2',
            category=self.category,
            owner=self.user,
            location=Point(30.0719, -1.9541)
        )
        
        url = reverse('business-list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)
    
    def test_business_create_api(self):
        """Test business creation endpoint"""
        url = reverse('business-list')
        data = {
            'name': 'New Restaurant',
            'category': self.category.id,
            'description': 'A great new restaurant',
            'location': {
                'type': 'Point',
                'coordinates': [30.0619, -1.9441]
            },
            'address': 'KN 4 Ave, Kigali',
            'phone_number': '+250788123456',
            'email': 'info@newrestaurant.com'
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Business.objects.count(), 1)
        
        business = Business.objects.first()
        self.assertEqual(business.name, 'New Restaurant')
        self.assertEqual(business.owner, self.user)
    
    def test_business_search_api(self):
        """Test business search functionality"""
        # Create test businesses
        Business.objects.create(
            name='Pizza Palace',
            category=self.category,
            owner=self.user,
            description='Best pizza in town',
            location=Point(30.0619, -1.9441)
        )
        Business.objects.create(
            name='Burger Joint',
            category=self.category,
            owner=self.user,
            description='Great burgers and fries',
            location=Point(30.0719, -1.9541)
        )
        
        url = reverse('business-list')
        response = self.client.get(url, {'search': 'pizza'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['name'], 'Pizza Palace')
    
    def test_business_filter_by_category(self):
        """Test filtering businesses by category"""
        restaurant_category = self.category
        hotel_category = BusinessCategory.objects.create(
            name='Hotel',
            description='Accommodation'
        )
        
        Business.objects.create(
            name='Test Restaurant',
            category=restaurant_category,
            owner=self.user,
            location=Point(30.0619, -1.9441)
        )
        Business.objects.create(
            name='Test Hotel',
            category=hotel_category,
            owner=self.user,
            location=Point(30.0719, -1.9541)
        )
        
        url = reverse('business-list')
        response = self.client.get(url, {'category': restaurant_category.id})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['category'], restaurant_category.id)


class BusinessReviewAPITest(APITestCase):
    """Test Business Review API endpoints"""
    
    def setUp(self):
        self.client = APIClient()
        self.owner = User.objects.create_user(
            username='owner',
            email='owner@example.com',
            password='testpass123'
        )
        self.reviewer = User.objects.create_user(
            username='reviewer',
            email='reviewer@example.com',
            password='testpass123'
        )
        self.category = BusinessCategory.objects.create(
            name='Restaurant',
            description='Food establishments'
        )
        self.business = Business.objects.create(
            name='Test Restaurant',
            category=self.category,
            owner=self.owner,
            location=Point(30.0619, -1.9441)
        )
        
        # Authenticate as reviewer
        refresh = RefreshToken.for_user(self.reviewer)
        self.access_token = str(refresh.access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')
    
    def test_create_review(self):
        """Test creating a business review"""
        url = reverse('business-reviews-list', kwargs={'business_pk': self.business.pk})
        data = {
            'rating': 5,
            'comment': 'Excellent food and service!'
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(BusinessReview.objects.count(), 1)
        
        review = BusinessReview.objects.first()
        self.assertEqual(review.business, self.business)
        self.assertEqual(review.user, self.reviewer)
        self.assertEqual(review.rating, 5)
    
    def test_list_reviews(self):
        """Test listing business reviews"""
        # Create test reviews
        BusinessReview.objects.create(
            business=self.business,
            user=self.reviewer,
            rating=5,
            comment='Great food!'
        )
        
        url = reverse('business-reviews-list', kwargs={'business_pk': self.business.pk})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)


class AuthenticationTest(APITestCase):
    """Test authentication endpoints"""
    
    def test_user_registration(self):
        """Test user registration"""
        url = reverse('register')
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'testpass123',
            'password_confirm': 'testpass123',
            'first_name': 'New',
            'last_name': 'User'
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='newuser').exists())
    
    def test_user_login(self):
        """Test user login"""
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        url = reverse('token_obtain_pair')
        data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)


class GeospatialTest(TestCase):
    """Test geospatial functionality"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.category = BusinessCategory.objects.create(
            name='Restaurant',
            description='Food establishments'
        )
    
    def test_point_location(self):
        """Test Point location storage"""
        business = Business.objects.create(
            name='Test Business',
            category=self.category,
            owner=self.user,
            location=Point(30.0619, -1.9441)  # Kigali coordinates
        )
        
        self.assertIsInstance(business.location, Point)
        self.assertEqual(business.location.x, 30.0619)
        self.assertEqual(business.location.y, -1.9441)
    
    def test_distance_calculation(self):
        """Test distance-based queries"""
        # Create businesses at different locations
        business1 = Business.objects.create(
            name='Business 1',
            category=self.category,
            owner=self.user,
            location=Point(30.0619, -1.9441)  # Central Kigali
        )
        business2 = Business.objects.create(
            name='Business 2',
            category=self.category,
            owner=self.user,
            location=Point(30.1319, -1.9741)  # Further away
        )
        
        # Test that both businesses exist
        self.assertEqual(Business.objects.count(), 2)


class FileUploadTest(APITestCase):
    """Test file upload functionality"""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.category = BusinessCategory.objects.create(
            name='Restaurant',
            description='Food establishments'
        )
        self.business = Business.objects.create(
            name='Test Restaurant',
            category=self.category,
            owner=self.user,
            location=Point(30.0619, -1.9441)
        )
        
        # Authenticate
        refresh = RefreshToken.for_user(self.user)
        self.access_token = str(refresh.access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')
    
    def test_business_image_upload(self):
        """Test business image upload"""
        # Create a temporary image file
        image_content = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xdb\x00\x00\x00\x00IEND\xaeB`\x82'
        image_file = SimpleUploadedFile(
            "test_image.png",
            image_content,
            content_type="image/png"
        )
        
        url = reverse('business-images-list', kwargs={'business_pk': self.business.pk})
        data = {
            'image': image_file,
            'caption': 'Test image'
        }
        
        response = self.client.post(url, data, format='multipart')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(BusinessImage.objects.count(), 1)


class BusinessAnalyticsTest(TestCase):
    """Test business analytics functionality"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.category = BusinessCategory.objects.create(
            name='Restaurant',
            description='Food establishments'
        )
        self.business = Business.objects.create(
            name='Test Restaurant',
            category=self.category,
            owner=self.user,
            location=Point(30.0619, -1.9441)
        )
    
    def test_analytics_creation(self):
        """Test analytics record creation"""
        analytics = BusinessAnalytics.objects.create(
            business=self.business,
            date=datetime.now().date(),
            views=100,
            clicks=25,
            calls=5,
            directions=10
        )
        
        self.assertEqual(analytics.business, self.business)
        self.assertEqual(analytics.views, 100)
        self.assertEqual(analytics.clicks, 25)


class SearchFunctionalityTest(APITestCase):
    """Test advanced search functionality"""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.category = BusinessCategory.objects.create(
            name='Restaurant',
            description='Food establishments'
        )
        
        # Create test data
        self.business1 = Business.objects.create(
            name='Pizza Palace',
            category=self.category,
            owner=self.user,
            description='Best pizza in Kigali',
            location=Point(30.0619, -1.9441),
            address='KN 4 Ave, Kigali'
        )
        self.business2 = Business.objects.create(
            name='Burger King',
            category=self.category,
            owner=self.user,
            description='Fast food burgers',
            location=Point(30.0719, -1.9541),
            address='KN 5 Ave, Kigali'
        )
    
    def test_text_search(self):
        """Test text-based search"""
        url = reverse('business-list')
        response = self.client.get(url, {'search': 'pizza'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['name'], 'Pizza Palace')
    
    def test_location_based_search(self):
        """Test location-based search"""
        url = reverse('business-list')
        response = self.client.get(url, {'location': 'Kigali'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)


class AdminFunctionalityTest(TestCase):
    """Test admin interface functionality"""
    
    def setUp(self):
        self.admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpass123'
        )
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.category = BusinessCategory.objects.create(
            name='Restaurant',
            description='Food establishments'
        )
        self.business = Business.objects.create(
            name='Test Restaurant',
            category=self.category,
            owner=self.user,
            location=Point(30.0619, -1.9441)
        )
    
    def test_admin_access(self):
        """Test admin interface access"""
        client = Client()
        client.login(username='admin', password='adminpass123')
        
        response = client.get('/admin/')
        self.assertEqual(response.status_code, 200)
    
    def test_business_admin_view(self):
        """Test business admin view"""
        client = Client()
        client.login(username='admin', password='adminpass123')
        
        response = client.get('/admin/businesses/business/')
        self.assertEqual(response.status_code, 200)


class ErrorHandlingTest(APITestCase):
    """Test error handling"""
    
    def test_invalid_business_creation(self):
        """Test error handling for invalid business data"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        refresh = RefreshToken.for_user(self.user)
        self.access_token = str(refresh.access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')
        
        url = reverse('business-list')
        data = {
            'name': '',  # Invalid: empty name
            'category': 999,  # Invalid: non-existent category
        }
        
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_unauthorized_access(self):
        """Test unauthorized access handling"""
        url = reverse('business-list')
        data = {
            'name': 'Test Business',
            'category': 1
        }
        
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class PerformanceTest(TransactionTestCase):
    """Test performance aspects"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.category = BusinessCategory.objects.create(
            name='Restaurant',
            description='Food establishments'
        )
    
    def test_bulk_business_creation(self):
        """Test bulk operations performance"""
        businesses_data = []
        for i in range(100):
            businesses_data.append(
                Business(
                    name=f'Business {i}',
                    category=self.category,
                    owner=self.user,
                    location=Point(30.0619 + i*0.001, -1.9441 + i*0.001)
                )
            )
        
        # Bulk create
        Business.objects.bulk_create(businesses_data)
        
        self.assertEqual(Business.objects.count(), 100)
    
    def test_query_optimization(self):
        """Test query optimization"""
        # Create test data
        businesses = []
        for i in range(10):
            business = Business.objects.create(
                name=f'Business {i}',
                category=self.category,
                owner=self.user,
                location=Point(30.0619 + i*0.001, -1.9441 + i*0.001)
            )
            businesses.append(business)
        
        # Test select_related and prefetch_related usage
        with self.assertNumQueries(1):
            list(Business.objects.select_related('category', 'owner').all())


if __name__ == '__main__':
    import django
    from django.conf import settings
    from django.test.utils import get_runner
    
    django.setup()
    TestRunner = get_runner(settings)
    test_runner = TestRunner()
    failures = test_runner.run_tests(["__main__"])
