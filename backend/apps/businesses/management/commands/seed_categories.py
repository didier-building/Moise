"""
BusiMap Rwanda - Seed Business Categories Command
Management command to populate the database with Rwanda-specific business categories
"""

from django.core.management.base import BaseCommand
from django.utils.text import slugify
from apps.businesses.models import BusinessCategory


class Command(BaseCommand):
    """
    Command to seed business categories for Rwanda
    """
    help = 'Seed business categories for BusiMap Rwanda'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing categories before seeding'
        )
    
    def handle(self, *args, **options):
        """Execute the command"""
        if options['clear']:
            self.stdout.write('Clearing existing categories...')
            BusinessCategory.objects.all().delete()
        
        self.stdout.write('Seeding business categories...')
        
        # Define category structure
        categories_data = [
            {
                'name': 'Restaurants & Food',
                'kinyarwanda_name': 'Resitora n\'Ibiryo',
                'french_name': 'Restaurants et Alimentation',
                'description': 'Dining establishments, food services, and culinary experiences',
                'icon': 'restaurant',
                'subcategories': [
                    {'name': 'Traditional Rwandan Cuisine', 'kinyarwanda_name': 'Ibiryo bya Rwanda', 'icon': 'local_dining'},
                    {'name': 'International Restaurants', 'kinyarwanda_name': 'Resitora mpuzamahanga', 'icon': 'public'},
                    {'name': 'Fast Food', 'kinyarwanda_name': 'Ibiryo byihuse', 'icon': 'fastfood'},
                    {'name': 'Cafes & Coffee Shops', 'kinyarwanda_name': 'Kafe n\'Ikawa', 'icon': 'local_cafe'},
                    {'name': 'Bars & Pubs', 'kinyarwanda_name': 'Bar n\'Pub', 'icon': 'local_bar'},
                    {'name': 'Street Food', 'kinyarwanda_name': 'Ibiryo byo mu muhanda', 'icon': 'food_truck'},
                    {'name': 'Bakeries', 'kinyarwanda_name': 'Amafuruni', 'icon': 'bakery_dining'},
                ]
            },
            {
                'name': 'Shopping & Retail',
                'kinyarwanda_name': 'Kugura n\'Gucuruza',
                'french_name': 'Shopping et Commerce',
                'description': 'Retail stores, markets, and shopping destinations',
                'icon': 'shopping_cart',
                'subcategories': [
                    {'name': 'Markets & Bazaars', 'kinyarwanda_name': 'Amasoko', 'icon': 'storefront'},
                    {'name': 'Supermarkets', 'kinyarwanda_name': 'Supermarket', 'icon': 'store'},
                    {'name': 'Clothing & Fashion', 'kinyarwanda_name': 'Imyenda n\'Imyambarire', 'icon': 'checkroom'},
                    {'name': 'Electronics', 'kinyarwanda_name': 'Ibikoresho bya elegitoronike', 'icon': 'devices'},
                    {'name': 'Crafts & Souvenirs', 'kinyarwanda_name': 'Ubukorikori n\'Urwibutso', 'icon': 'handyman'},
                    {'name': 'Pharmacies', 'kinyarwanda_name': 'Farumasi', 'icon': 'local_pharmacy'},
                ]
            },
            {
                'name': 'Healthcare & Medical',
                'kinyarwanda_name': 'Ubuvuzi n\'Ubuzima',
                'french_name': 'Santé et Médical',
                'description': 'Medical facilities, healthcare services, and wellness centers',
                'icon': 'local_hospital',
                'subcategories': [
                    {'name': 'Hospitals', 'kinyarwanda_name': 'Ibitaro', 'icon': 'local_hospital'},
                    {'name': 'Clinics', 'kinyarwanda_name': 'Kliniki', 'icon': 'medical_services'},
                    {'name': 'Dental Care', 'kinyarwanda_name': 'Kwivuza amenyo', 'icon': 'dentistry'},
                    {'name': 'Traditional Medicine', 'kinyarwanda_name': 'Ubuvuzi gakondo', 'icon': 'spa'},
                    {'name': 'Laboratories', 'kinyarwanda_name': 'Laboratoire', 'icon': 'biotech'},
                ]
            },
            {
                'name': 'Education & Training',
                'kinyarwanda_name': 'Uburezi n\'Amahugurwa',
                'french_name': 'Éducation et Formation',
                'description': 'Educational institutions and training centers',
                'icon': 'school',
                'subcategories': [
                    {'name': 'Universities', 'kinyarwanda_name': 'Kaminuza', 'icon': 'school'},
                    {'name': 'Schools', 'kinyarwanda_name': 'Amashuri', 'icon': 'account_balance'},
                    {'name': 'Vocational Training', 'kinyarwanda_name': 'Amahugurwa y\'umwuga', 'icon': 'engineering'},
                    {'name': 'Language Schools', 'kinyarwanda_name': 'Amashuri y\'indimi', 'icon': 'translate'},
                    {'name': 'Computer Training', 'kinyarwanda_name': 'Amahugurwa ya mudasobwa', 'icon': 'computer'},
                ]
            },
            {
                'name': 'Transportation',
                'kinyarwanda_name': 'Gutwara abantu n\'ibintu',
                'french_name': 'Transport',
                'description': 'Transportation services and related businesses',
                'icon': 'directions_bus',
                'subcategories': [
                    {'name': 'Bus Services', 'kinyarwanda_name': 'Serivisi z\'amabisi', 'icon': 'directions_bus'},
                    {'name': 'Taxi Services', 'kinyarwanda_name': 'Serivisi za takisi', 'icon': 'local_taxi'},
                    {'name': 'Car Rental', 'kinyarwanda_name': 'Gukodesha imodoka', 'icon': 'car_rental'},
                    {'name': 'Motorcycle Taxi', 'kinyarwanda_name': 'Moto-takisi', 'icon': 'two_wheeler'},
                    {'name': 'Bicycle Rental', 'kinyarwanda_name': 'Gukodesha amagare', 'icon': 'pedal_bike'},
                ]
            },
            {
                'name': 'Accommodation',
                'kinyarwanda_name': 'Aho gutura',
                'french_name': 'Hébergement',
                'description': 'Hotels, lodges, and accommodation services',
                'icon': 'hotel',
                'subcategories': [
                    {'name': 'Hotels', 'kinyarwanda_name': 'Hôtel', 'icon': 'hotel'},
                    {'name': 'Guesthouses', 'kinyarwanda_name': 'Inzu z\'abashyitsi', 'icon': 'house'},
                    {'name': 'Lodges & Resorts', 'kinyarwanda_name': 'Lodge n\'Resort', 'icon': 'cabin'},
                    {'name': 'Hostels', 'kinyarwanda_name': 'Hostel', 'icon': 'bed'},
                    {'name': 'Camping', 'kinyarwanda_name': 'Gukampa', 'icon': 'outdoor_grill'},
                ]
            },
            {
                'name': 'Entertainment & Recreation',
                'kinyarwanda_name': 'Imyidagaduro n\'Kwidagadura',
                'french_name': 'Divertissement et Loisirs',
                'description': 'Entertainment venues and recreational activities',
                'icon': 'sports_esports',
                'subcategories': [
                    {'name': 'Cinemas', 'kinyarwanda_name': 'Sinema', 'icon': 'local_movies'},
                    {'name': 'Sports Facilities', 'kinyarwanda_name': 'Ibikoresho bya siporo', 'icon': 'sports_soccer'},
                    {'name': 'Parks & Gardens', 'kinyarwanda_name': 'Parike n\'Ubusitani', 'icon': 'park'},
                    {'name': 'Nightlife', 'kinyarwanda_name': 'Ubuzima bw\'ijoro', 'icon': 'nightlife'},
                    {'name': 'Cultural Centers', 'kinyarwanda_name': 'Ibigo by\'umuco', 'icon': 'museum'},
                ]
            },
            {
                'name': 'Professional Services',
                'kinyarwanda_name': 'Serivisi z\'Umwuga',
                'french_name': 'Services Professionnels',
                'description': 'Business and professional service providers',
                'icon': 'business_center',
                'subcategories': [
                    {'name': 'Legal Services', 'kinyarwanda_name': 'Serivisi z\'amategeko', 'icon': 'gavel'},
                    {'name': 'Accounting & Finance', 'kinyarwanda_name': 'Ibaruramari n\'Imari', 'icon': 'account_balance'},
                    {'name': 'Consulting', 'kinyarwanda_name': 'Inama', 'icon': 'support_agent'},
                    {'name': 'Real Estate', 'kinyarwanda_name': 'Imitungo itimukanwa', 'icon': 'home_work'},
                    {'name': 'Insurance', 'kinyarwanda_name': 'Ubwishingizi', 'icon': 'security'},
                    {'name': 'Marketing & Advertising', 'kinyarwanda_name': 'Kwamamaza', 'icon': 'campaign'},
                ]
            },
            {
                'name': 'Technology & IT',
                'kinyarwanda_name': 'Ikoranabuhanga n\'IT',
                'french_name': 'Technologie et IT',
                'description': 'Technology services and IT solutions',
                'icon': 'computer',
                'subcategories': [
                    {'name': 'Software Development', 'kinyarwanda_name': 'Gutegura porogaramu', 'icon': 'code'},
                    {'name': 'Web Design', 'kinyarwanda_name': 'Gushushanya urubuga', 'icon': 'web'},
                    {'name': 'IT Support', 'kinyarwanda_name': 'Inkunga ya IT', 'icon': 'support'},
                    {'name': 'Mobile Services', 'kinyarwanda_name': 'Serivisi z\'igikoresho', 'icon': 'smartphone'},
                    {'name': 'Internet Cafes', 'kinyarwanda_name': 'Kafe z\'interineti', 'icon': 'wifi'},
                ]
            },
            {
                'name': 'Beauty & Personal Care',
                'kinyarwanda_name': 'Ubwiza n\'Kwita ku mubiri',
                'french_name': 'Beauté et Soins Personnels',
                'description': 'Beauty salons, spas, and personal care services',
                'icon': 'spa',
                'subcategories': [
                    {'name': 'Hair Salons', 'kinyarwanda_name': 'Salon z\'umusatsi', 'icon': 'content_cut'},
                    {'name': 'Beauty Salons', 'kinyarwanda_name': 'Salon z\'ubwiza', 'icon': 'face'},
                    {'name': 'Barbershops', 'kinyarwanda_name': 'Salon z\'abagabo', 'icon': 'cut'},
                    {'name': 'Nail Salons', 'kinyarwanda_name': 'Salon z\'amakoma', 'icon': 'brush'},
                    {'name': 'Massage & Spa', 'kinyarwanda_name': 'Gukanda n\'Spa', 'icon': 'spa'},
                ]
            }
        ]
        
        # Create categories
        created_count = 0
        for category_data in categories_data:
            subcategories_data = category_data.pop('subcategories', [])
            
            # Create parent category
            category, created = BusinessCategory.objects.get_or_create(
                name=category_data['name'],
                defaults={
                    'slug': slugify(category_data['name']),
                    'description': category_data.get('description', ''),
                    'icon': category_data.get('icon', ''),
                    'kinyarwanda_name': category_data.get('kinyarwanda_name', ''),
                    'french_name': category_data.get('french_name', ''),
                    'display_order': created_count,
                    'is_active': True
                }
            )
            
            if created:
                created_count += 1
                self.stdout.write(f'  Created category: {category.name}')
            
            # Create subcategories
            for i, subcat_data in enumerate(subcategories_data):
                subcategory, sub_created = BusinessCategory.objects.get_or_create(
                    name=subcat_data['name'],
                    parent=category,
                    defaults={
                        'slug': slugify(subcat_data['name']),
                        'icon': subcat_data.get('icon', ''),
                        'kinyarwanda_name': subcat_data.get('kinyarwanda_name', ''),
                        'french_name': subcat_data.get('french_name', ''),
                        'display_order': i,
                        'is_active': True
                    }
                )
                
                if sub_created:
                    created_count += 1
                    self.stdout.write(f'    Created subcategory: {subcategory.name}')
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully seeded {created_count} business categories for Rwanda!'
            )
        )
