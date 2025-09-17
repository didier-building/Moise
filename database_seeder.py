"""
BusiMap Rwanda - Database Seeder
Script to populate database with comprehensive sample data
"""

import os
import sys
import django
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.contrib.gis.geos import Point
from datetime import datetime, time, date
from decimal import Decimal

# Add the backend directory to the Python path
sys.path.append('/home/web3dev/Documents/Moise/busimap-rwanda/backend')

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from businesses.models import (
    BusinessCategory, Business, BusinessHours, BusinessImage, 
    BusinessReview, BusinessClaim, BusinessAnalytics, UserProfile
)

User = get_user_model()


class DatabaseSeeder:
    """Comprehensive database seeder for BusiMap Rwanda"""
    
    def __init__(self):
        self.created_counts = {}
    
    def seed_all(self):
        """Seed all data in correct order"""
        print("🌱 Starting BusiMap Rwanda database seeding...")
        
        # Seed in dependency order
        self.seed_users()
        self.seed_user_profiles()
        self.seed_business_categories()
        self.seed_businesses()
        self.seed_business_hours()
        self.seed_business_reviews()
        self.seed_business_claims()
        self.seed_business_analytics()
        
        self.print_summary()
        print("✅ Database seeding completed successfully!")
    
    def seed_users(self):
        """Create users"""
        print("👥 Creating users...")
        
        users_data = [
            {
                'username': 'admin',
                'email': 'admin@busimap.rw',
                'first_name': 'System',
                'last_name': 'Administrator',
                'is_staff': True,
                'is_superuser': True,
                'password': 'admin123'
            },
            {
                'username': 'john_uwimana',
                'email': 'john@business.rw',
                'first_name': 'John',
                'last_name': 'Uwimana',
                'password': 'john123'
            },
            {
                'username': 'marie_mukamana',
                'email': 'marie@gmail.com',
                'first_name': 'Marie',
                'last_name': 'Mukamana',
                'password': 'marie123'
            },
            {
                'username': 'peter_habimana',
                'email': 'peter@hotel.rw',
                'first_name': 'Peter',
                'last_name': 'Habimana',
                'password': 'peter123'
            },
            {
                'username': 'alice_uwase',
                'email': 'alice@pharmacy.rw',
                'first_name': 'Alice',
                'last_name': 'Uwase',
                'password': 'alice123'
            }
        ]
        
        created_count = 0
        for user_data in users_data:
            if not User.objects.filter(username=user_data['username']).exists():
                password = user_data.pop('password')
                user = User.objects.create_user(**user_data)
                user.set_password(password)
                user.save()
                created_count += 1
                print(f"   ✅ Created user: {user.username}")
        
        self.created_counts['users'] = created_count
    
    def seed_user_profiles(self):
        """Create user profiles"""
        print("📝 Creating user profiles...")
        
        profiles_data = [
            {
                'username': 'admin',
                'phone_number': '+250788000001',
                'preferred_language': 'en',
                'bio': 'System administrator for BusiMap Rwanda',
                'location': 'Kigali, Rwanda'
            },
            {
                'username': 'john_uwimana',
                'phone_number': '+250788123456',
                'preferred_language': 'rw',
                'bio': 'Ndabakirana muri resitora nziza ya Kigali',
                'location': 'Nyarugenge, Kigali',
                'birth_date': date(1985, 6, 15),
                'gender': 'M'
            },
            {
                'username': 'marie_mukamana',
                'phone_number': '+250788234567',
                'preferred_language': 'fr',
                'bio': 'Propriétaire d\'un salon de beauté moderne',
                'location': 'Gasabo, Kigali',
                'birth_date': date(1990, 12, 3),
                'gender': 'F'
            },
            {
                'username': 'peter_habimana',
                'phone_number': '+250788345678',
                'preferred_language': 'en',
                'bio': 'Hotel manager with 10+ years experience',
                'location': 'Musanze, Northern Province',
                'birth_date': date(1980, 8, 22),
                'gender': 'M'
            },
            {
                'username': 'alice_uwase',
                'phone_number': '+250788456789',
                'preferred_language': 'en',
                'bio': 'Licensed pharmacist serving the community',
                'location': 'Huye, Southern Province',
                'birth_date': date(1988, 3, 17),
                'gender': 'F'
            }
        ]
        
        created_count = 0
        for profile_data in profiles_data:
            username = profile_data.pop('username')
            try:
                user = User.objects.get(username=username)
                profile, created = UserProfile.objects.get_or_create(
                    user=user,
                    defaults=profile_data
                )
                if created:
                    created_count += 1
                    print(f"   ✅ Created profile for: {username}")
            except User.DoesNotExist:
                print(f"   ❌ User {username} not found")
        
        self.created_counts['profiles'] = created_count
    
    def seed_business_categories(self):
        """Create business categories"""
        print("🏷️ Creating business categories...")
        
        categories_data = [
            {
                'name': 'Restaurant',
                'name_rw': 'Resitora',
                'name_fr': 'Restaurant',
                'description': 'Food and dining establishments',
                'icon': '🍽️'
            },
            {
                'name': 'Hotel',
                'name_rw': 'Hoteli',
                'name_fr': 'Hôtel',
                'description': 'Accommodation and lodging',
                'icon': '🏨'
            },
            {
                'name': 'Pharmacy',
                'name_rw': 'Farumasi',
                'name_fr': 'Pharmacie',
                'description': 'Healthcare and medicine',
                'icon': '💊'
            },
            {
                'name': 'Shopping',
                'name_rw': 'Guhaha',
                'name_fr': 'Shopping',
                'description': 'Retail and shopping centers',
                'icon': '🛍️'
            },
            {
                'name': 'Beauty Salon',
                'name_rw': 'Salon yo kwisana',
                'name_fr': 'Salon de beauté',
                'description': 'Beauty and personal care services',
                'icon': '💄'
            },
            {
                'name': 'Auto Repair',
                'name_rw': 'Gusana imodoka',
                'name_fr': 'Réparation auto',
                'description': 'Vehicle maintenance and repair',
                'icon': '🔧'
            },
            {
                'name': 'Bank',
                'name_rw': 'Banki',
                'name_fr': 'Banque',
                'description': 'Financial services',
                'icon': '🏦'
            },
            {
                'name': 'School',
                'name_rw': 'Ishuri',
                'name_fr': 'École',
                'description': 'Educational institutions',
                'icon': '🏫'
            },
            {
                'name': 'Hospital',
                'name_rw': 'Hospitali',
                'name_fr': 'Hôpital',
                'description': 'Healthcare facilities',
                'icon': '🏥'
            },
            {
                'name': 'Transport',
                'name_rw': 'Ubwikorezi',
                'name_fr': 'Transport',
                'description': 'Transportation services',
                'icon': '🚗'
            }
        ]
        
        created_count = 0
        for category_data in categories_data:
            category, created = BusinessCategory.objects.get_or_create(
                name=category_data['name'],
                defaults=category_data
            )
            if created:
                created_count += 1
                print(f"   ✅ Created category: {category.name}")
        
        self.created_counts['categories'] = created_count
    
    def seed_businesses(self):
        """Create businesses"""
        print("🏢 Creating businesses...")
        
        businesses_data = [
            {
                'name': 'Kigali Serena Hotel',
                'category': 'Hotel',
                'owner': 'peter_habimana',
                'description': 'Luxury hotel in the heart of Kigali with world-class amenities and service. Perfect for business travelers and tourists.',
                'address': 'KN 3 Ave, Kigali City Center',
                'coordinates': [30.0619, -1.9441],
                'phone_number': '+250252597100',
                'email': 'reservations@serena.rw',
                'website': 'https://www.serenahotels.com/kigali',
                'price_range': 4,
                'is_verified': True,
                'is_featured': True,
                'tags': ['luxury', 'business', 'conference', 'restaurant', 'spa'],
                'amenities': ['WiFi', 'Restaurant', 'Spa', 'Gym', 'Pool', 'Conference Rooms']
            },
            {
                'name': 'Heaven Restaurant Kigali',
                'category': 'Restaurant',
                'owner': 'john_uwimana',
                'description': 'Authentic Rwandan cuisine with modern twist. Traditional dishes prepared with fresh local ingredients. Nyama n\'ubuki, igikoma, and more!',
                'address': 'KG 7 Ave, Kimisagara',
                'coordinates': [30.0588, -1.9606],
                'phone_number': '+250788123456',
                'email': 'info@heavenrestaurant.rw',
                'website': 'https://heavenrestaurant.rw',
                'price_range': 2,
                'is_verified': True,
                'is_featured': True,
                'tags': ['traditional', 'local food', 'igikoma', 'ubuki', 'family'],
                'amenities': ['WiFi', 'Takeaway', 'Delivery', 'Parking', 'Outdoor Seating']
            },
            {
                'name': 'Pharmacie Ubuzima',
                'category': 'Pharmacy',
                'owner': 'alice_uwase',
                'description': 'Pharmacie moderne avec une large gamme de médicaments et produits de santé. Service 24/7 disponible.',
                'address': 'Avenue de la Paix, Huye',
                'coordinates': [29.7394, -2.5967],
                'phone_number': '+250788456789',
                'email': 'info@ubuzima.rw',
                'website': 'https://ubuzima.rw',
                'price_range': 2,
                'is_verified': True,
                'tags': ['pharmacy', '24/7', 'health', 'medicine', 'consultation'],
                'amenities': ['24/7 Service', 'Consultation', 'Delivery', 'Insurance']
            },
            {
                'name': 'Kigali City Market',
                'category': 'Shopping',
                'owner': 'admin',
                'description': 'Largest traditional market in Kigali. Fresh produce, textiles, crafts, and everything you need for daily life.',
                'address': 'Nyabugogo, Kigali',
                'coordinates': [30.0445, -1.9378],
                'phone_number': '+250788111222',
                'email': 'info@kigalimarket.rw',
                'price_range': 1,
                'is_verified': True,
                'is_featured': True,
                'tags': ['market', 'fresh produce', 'crafts', 'textiles', 'traditional'],
                'amenities': ['Parking', 'ATM', 'Food Court', 'Security']
            },
            {
                'name': 'Bella Salon & Spa',
                'category': 'Beauty Salon',
                'owner': 'marie_mukamana',
                'description': 'Salon de beauté moderne offrant des services complets: coiffure, manucure, pédicure, soins du visage et massage.',
                'address': 'KN 82 St, Gasabo',
                'coordinates': [30.1068, -1.9403],
                'phone_number': '+250788234567',
                'email': 'bella@beauty.rw',
                'website': 'https://bellasalon.rw',
                'price_range': 3,
                'is_verified': True,
                'tags': ['beauty', 'spa', 'massage', 'manicure', 'hair'],
                'amenities': ['WiFi', 'Appointment Booking', 'Parking', 'AC']
            },
            {
                'name': 'Virunga Lodge',
                'category': 'Hotel',
                'owner': 'peter_habimana',
                'description': 'Eco-lodge near Volcanoes National Park. Perfect base for gorilla trekking with stunning mountain views.',
                'address': 'Musanze, Northern Province',
                'coordinates': [29.6357, -1.4969],
                'phone_number': '+250788345678',
                'email': 'reservations@virungalodge.rw',
                'website': 'https://virungalodge.rw',
                'price_range': 4,
                'is_verified': True,
                'is_featured': True,
                'tags': ['eco-lodge', 'gorilla trekking', 'nature', 'mountains', 'luxury'],
                'amenities': ['Restaurant', 'WiFi', 'Tour Guide', 'Transport', 'Spa']
            },
            {
                'name': 'Moto Service Plus',
                'category': 'Auto Repair',
                'owner': 'john_uwimana',
                'description': 'Garage ya moto zose - gusana, guhindura amavuta, gusimbura ibice. Service wa mbere mu Kigali.',
                'address': 'Remera, Gasabo',
                'coordinates': [30.1127, -1.9242],
                'phone_number': '+250788567890',
                'email': 'motoservice@garage.rw',
                'price_range': 2,
                'is_verified': True,
                'tags': ['auto repair', 'motorcycles', 'cars', 'service', 'parts'],
                'amenities': ['Parking', 'Waiting Area', 'Parts Store', 'Towing']
            },
            {
                'name': 'BK Arena Food Court',
                'category': 'Restaurant',
                'owner': 'admin',
                'description': 'Modern food court at BK Arena with multiple dining options. Fast food, local cuisine, and international dishes.',
                'address': 'BK Arena, Remera',
                'coordinates': [30.1105, -1.9195],
                'phone_number': '+250788999888',
                'email': 'foodcourt@bkarena.rw',
                'website': 'https://bkarena.rw/dining',
                'price_range': 2,
                'is_verified': True,
                'tags': ['food court', 'fast food', 'international', 'modern', 'arena'],
                'amenities': ['WiFi', 'AC', 'Multiple Options', 'Parking', 'Events']
            }
        ]
        
        created_count = 0
        for business_data in businesses_data:
            # Get category and owner
            category = BusinessCategory.objects.get(name=business_data['category'])
            owner = User.objects.get(username=business_data['owner'])
            
            # Create business if it doesn't exist
            business, created = Business.objects.get_or_create(
                name=business_data['name'],
                defaults={
                    'category': category,
                    'owner': owner,
                    'description': business_data['description'],
                    'address': business_data['address'],
                    'location': Point(business_data['coordinates'][0], business_data['coordinates'][1]),
                    'phone_number': business_data['phone_number'],
                    'email': business_data['email'],
                    'website': business_data.get('website'),
                    'price_range': business_data['price_range'],
                    'is_verified': business_data.get('is_verified', False),
                    'is_featured': business_data.get('is_featured', False),
                    'tags': business_data.get('tags', []),
                    'amenities': business_data.get('amenities', [])
                }
            )
            
            if created:
                created_count += 1
                print(f"   ✅ Created business: {business.name}")
        
        self.created_counts['businesses'] = created_count
    
    def seed_business_hours(self):
        """Create business hours"""
        print("🕐 Creating business hours...")
        
        # Standard business hours templates
        hours_templates = {
            'hotel_24_7': [
                {'day': 0, 'open': '00:00', 'close': '23:59', 'closed': False},
                {'day': 1, 'open': '00:00', 'close': '23:59', 'closed': False},
                {'day': 2, 'open': '00:00', 'close': '23:59', 'closed': False},
                {'day': 3, 'open': '00:00', 'close': '23:59', 'closed': False},
                {'day': 4, 'open': '00:00', 'close': '23:59', 'closed': False},
                {'day': 5, 'open': '00:00', 'close': '23:59', 'closed': False},
                {'day': 6, 'open': '00:00', 'close': '23:59', 'closed': False},
            ],
            'restaurant_closed_sunday': [
                {'day': 0, 'open': None, 'close': None, 'closed': True},
                {'day': 1, 'open': '11:00', 'close': '22:00', 'closed': False},
                {'day': 2, 'open': '11:00', 'close': '22:00', 'closed': False},
                {'day': 3, 'open': '11:00', 'close': '22:00', 'closed': False},
                {'day': 4, 'open': '11:00', 'close': '22:00', 'closed': False},
                {'day': 5, 'open': '11:00', 'close': '23:00', 'closed': False},
                {'day': 6, 'open': '11:00', 'close': '23:00', 'closed': False},
            ],
            'market_hours': [
                {'day': 0, 'open': '08:00', 'close': '16:00', 'closed': False},
                {'day': 1, 'open': '06:00', 'close': '18:00', 'closed': False},
                {'day': 2, 'open': '06:00', 'close': '18:00', 'closed': False},
                {'day': 3, 'open': '06:00', 'close': '18:00', 'closed': False},
                {'day': 4, 'open': '06:00', 'close': '18:00', 'closed': False},
                {'day': 5, 'open': '06:00', 'close': '18:00', 'closed': False},
                {'day': 6, 'open': '06:00', 'close': '18:00', 'closed': False},
            ],
            'business_hours': [
                {'day': 0, 'open': None, 'close': None, 'closed': True},
                {'day': 1, 'open': '08:00', 'close': '19:00', 'closed': False},
                {'day': 2, 'open': '08:00', 'close': '19:00', 'closed': False},
                {'day': 3, 'open': '08:00', 'close': '19:00', 'closed': False},
                {'day': 4, 'open': '08:00', 'close': '19:00', 'closed': False},
                {'day': 5, 'open': '08:00', 'close': '20:00', 'closed': False},
                {'day': 6, 'open': '08:00', 'close': '20:00', 'closed': False},
            ]
        }
        
        # Map businesses to hour templates
        business_hours_mapping = {
            'Kigali Serena Hotel': 'hotel_24_7',
            'Virunga Lodge': 'hotel_24_7',
            'Heaven Restaurant Kigali': 'restaurant_closed_sunday',
            'BK Arena Food Court': 'restaurant_closed_sunday',
            'Pharmacie Ubuzima': 'hotel_24_7',  # 24/7 pharmacy
            'Kigali City Market': 'market_hours',
            'Bella Salon & Spa': 'business_hours',
            'Moto Service Plus': 'business_hours'
        }
        
        created_count = 0
        for business_name, template_name in business_hours_mapping.items():
            try:
                business = Business.objects.get(name=business_name)
                template = hours_templates[template_name]
                
                for day_data in template:
                    opening_time = time.fromisoformat(day_data['open']) if day_data['open'] else None
                    closing_time = time.fromisoformat(day_data['close']) if day_data['close'] else None
                    
                    hours, created = BusinessHours.objects.get_or_create(
                        business=business,
                        day_of_week=day_data['day'],
                        defaults={
                            'opening_time': opening_time,
                            'closing_time': closing_time,
                            'is_closed': day_data['closed']
                        }
                    )
                    
                    if created:
                        created_count += 1
                        
            except Business.DoesNotExist:
                continue
        
        print(f"   ✅ Created {created_count} business hour entries")
        self.created_counts['business_hours'] = created_count
    
    def seed_business_reviews(self):
        """Create business reviews"""
        print("⭐ Creating business reviews...")
        
        reviews_data = [
            {
                'business': 'Kigali Serena Hotel',
                'user': 'marie_mukamana',
                'rating': 5,
                'comment': 'Excellent service and beautiful rooms. Staff is very professional and helpful. The restaurant food is amazing!'
            },
            {
                'business': 'Kigali Serena Hotel',
                'user': 'alice_uwase',
                'rating': 5,
                'comment': 'Perfect location in city center. Clean, comfortable, and great breakfast. Highly recommended for business travelers.'
            },
            {
                'business': 'Heaven Restaurant Kigali',
                'user': 'peter_habimana',
                'rating': 5,
                'comment': 'Ibiryo byiza cyane! Traditional Rwandan food at its best. Igikoma cyabo ni kimwe mu bimenyereye cyane. Highly recommend!'
            },
            {
                'business': 'Heaven Restaurant Kigali',
                'user': 'admin',
                'rating': 4,
                'comment': 'Great atmosphere and delicious local dishes. Service could be faster during peak hours but overall excellent experience.'
            },
            {
                'business': 'Pharmacie Ubuzima',
                'user': 'john_uwimana',
                'rating': 4,
                'comment': 'Pharmacie très bien équipée. Personnel compétent et service rapide. Prix raisonnables. Recommended!'
            },
            {
                'business': 'Kigali City Market',
                'user': 'marie_mukamana',
                'rating': 4,
                'comment': 'Great variety of fresh produce and good prices. Can get crowded but that\'s expected for such a popular market.'
            },
            {
                'business': 'Bella Salon & Spa',
                'user': 'peter_habimana',
                'rating': 5,
                'comment': 'Service exceptionnel! Marie and her team are true professionals. Very clean and modern facilities. Will definitely return!'
            },
            {
                'business': 'Virunga Lodge',
                'user': 'john_uwimana',
                'rating': 5,
                'comment': 'Amazing experience! Perfect location for gorilla trekking. Staff arranged everything perfectly. Luxury in the wilderness!'
            },
            {
                'business': 'Moto Service Plus',
                'user': 'alice_uwase',
                'rating': 4,
                'comment': 'Good service for motorcycle repairs. Fair prices and quick turnaround. John knows his stuff!'
            },
            {
                'business': 'BK Arena Food Court',
                'user': 'marie_mukamana',
                'rating': 4,
                'comment': 'Convenient location at BK Arena. Good variety of food options. Perfect for events and games.'
            }
        ]
        
        created_count = 0
        for review_data in reviews_data:
            try:
                business = Business.objects.get(name=review_data['business'])
                user = User.objects.get(username=review_data['user'])
                
                review, created = BusinessReview.objects.get_or_create(
                    business=business,
                    user=user,
                    defaults={
                        'rating': review_data['rating'],
                        'comment': review_data['comment'],
                        'is_approved': True
                    }
                )
                
                if created:
                    created_count += 1
                    print(f"   ✅ Created review for {business.name}")
                    
            except (Business.DoesNotExist, User.DoesNotExist):
                continue
        
        self.created_counts['reviews'] = created_count
    
    def seed_business_claims(self):
        """Create business claims"""
        print("🏷️ Creating business claims...")
        
        claims_data = [
            {
                'business': 'Heaven Restaurant Kigali',
                'user': 'john_uwimana',
                'message': 'I am the owner of Heaven Restaurant. This is my business that I opened in February 2024.',
                'status': 'approved'
            },
            {
                'business': 'Bella Salon & Spa',
                'user': 'marie_mukamana',
                'message': 'Je suis la propriétaire de Bella Salon & Spa. Voici mon permis d\'exploitation.',
                'status': 'approved'
            },
            {
                'business': 'Moto Service Plus',
                'user': 'john_uwimana',
                'message': 'Moto Service Plus ni garage yanjye. Nayifunguye muri Mata 2024.',
                'status': 'approved'
            }
        ]
        
        created_count = 0
        for claim_data in claims_data:
            try:
                business = Business.objects.get(name=claim_data['business'])
                user = User.objects.get(username=claim_data['user'])
                admin = User.objects.get(username='admin')
                
                claim, created = BusinessClaim.objects.get_or_create(
                    business=business,
                    user=user,
                    defaults={
                        'message': claim_data['message'],
                        'status': claim_data['status'],
                        'processed_by': admin,
                        'admin_notes': 'Business ownership verified during seeding'
                    }
                )
                
                if created:
                    created_count += 1
                    print(f"   ✅ Created claim for {business.name}")
                    
            except (Business.DoesNotExist, User.DoesNotExist):
                continue
        
        self.created_counts['claims'] = created_count
    
    def seed_business_analytics(self):
        """Create business analytics"""
        print("📊 Creating business analytics...")
        
        import random
        from datetime import date, timedelta
        
        created_count = 0
        businesses = Business.objects.all()
        
        # Create analytics for the last 30 days
        for business in businesses:
            for i in range(30):
                analytics_date = date.today() - timedelta(days=i)
                
                # Generate realistic analytics data
                base_views = random.randint(20, 200)
                views = base_views + random.randint(-10, 50)
                clicks = max(1, int(views * random.uniform(0.1, 0.4)))
                calls = max(0, int(clicks * random.uniform(0.1, 0.3)))
                directions = max(0, int(clicks * random.uniform(0.2, 0.6)))
                
                analytics, created = BusinessAnalytics.objects.get_or_create(
                    business=business,
                    date=analytics_date,
                    defaults={
                        'views': views,
                        'clicks': clicks,
                        'calls': calls,
                        'directions': directions
                    }
                )
                
                if created:
                    created_count += 1
        
        print(f"   ✅ Created {created_count} analytics entries")
        self.created_counts['analytics'] = created_count
    
    def print_summary(self):
        """Print seeding summary"""
        print("\n📈 SEEDING SUMMARY:")
        print("=" * 40)
        for model, count in self.created_counts.items():
            print(f"   {model.title()}: {count}")
        print("=" * 40)


if __name__ == "__main__":
    seeder = DatabaseSeeder()
    seeder.seed_all()
