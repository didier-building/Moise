"""
BusiMap Rwanda - Database Fixtures
Complete sample data for development and testing
"""

import json
from datetime import datetime, time
from decimal import Decimal

# Sample data structure for BusiMap Rwanda database

SAMPLE_DATABASE_DATA = {
    "users": [
        {
            "id": 1,
            "username": "admin",
            "email": "admin@busimap.rw",
            "first_name": "System",
            "last_name": "Administrator",
            "is_staff": True,
            "is_superuser": True,
            "is_active": True,
            "password": "pbkdf2_sha256$390000$...",  # Will be set during creation
            "date_joined": "2024-01-01T00:00:00Z"
        },
        {
            "id": 2,
            "username": "john_uwimana",
            "email": "john@business.rw",
            "first_name": "John",
            "last_name": "Uwimana",
            "is_staff": False,
            "is_superuser": False,
            "is_active": True,
            "date_joined": "2024-02-15T10:30:00Z"
        },
        {
            "id": 3,
            "username": "marie_mukamana",
            "email": "marie@gmail.com",
            "first_name": "Marie",
            "last_name": "Mukamana",
            "is_staff": False,
            "is_superuser": False,
            "is_active": True,
            "date_joined": "2024-03-20T14:15:00Z"
        },
        {
            "id": 4,
            "username": "peter_habimana",
            "email": "peter@hotel.rw",
            "first_name": "Peter",
            "last_name": "Habimana",
            "is_staff": False,
            "is_superuser": False,
            "is_active": True,
            "date_joined": "2024-04-10T09:45:00Z"
        },
        {
            "id": 5,
            "username": "alice_uwase",
            "email": "alice@pharmacy.rw",
            "first_name": "Alice",
            "last_name": "Uwase",
            "is_staff": False,
            "is_superuser": False,
            "is_active": True,
            "date_joined": "2024-05-05T16:20:00Z"
        }
    ],
    
    "user_profiles": [
        {
            "id": 1,
            "user_id": 1,
            "phone_number": "+250788000001",
            "preferred_language": "en",
            "bio": "System administrator for BusiMap Rwanda",
            "location": "Kigali, Rwanda",
            "birth_date": None,
            "gender": None,
            "receive_notifications": True,
            "receive_marketing_emails": False
        },
        {
            "id": 2,
            "user_id": 2,
            "phone_number": "+250788123456",
            "preferred_language": "rw",
            "bio": "Ndabakirana muri resitora nziza ya Kigali",
            "location": "Nyarugenge, Kigali",
            "birth_date": "1985-06-15",
            "gender": "M",
            "receive_notifications": True,
            "receive_marketing_emails": True
        },
        {
            "id": 3,
            "user_id": 3,
            "phone_number": "+250788234567",
            "preferred_language": "fr",
            "bio": "Propriétaire d'un salon de beauté moderne",
            "location": "Gasabo, Kigali",
            "birth_date": "1990-12-03",
            "gender": "F",
            "receive_notifications": True,
            "receive_marketing_emails": True
        },
        {
            "id": 4,
            "user_id": 4,
            "phone_number": "+250788345678",
            "preferred_language": "en",
            "bio": "Hotel manager with 10+ years experience",
            "location": "Musanze, Northern Province",
            "birth_date": "1980-08-22",
            "gender": "M",
            "receive_notifications": True,
            "receive_marketing_emails": False
        },
        {
            "id": 5,
            "user_id": 5,
            "phone_number": "+250788456789",
            "preferred_language": "en",
            "bio": "Licensed pharmacist serving the community",
            "location": "Huye, Southern Province",
            "birth_date": "1988-03-17",
            "gender": "F",
            "receive_notifications": True,
            "receive_marketing_emails": True
        }
    ],
    
    "business_categories": [
        {
            "id": 1,
            "name": "Restaurant",
            "name_rw": "Resitora",
            "name_fr": "Restaurant",
            "slug": "restaurant",
            "description": "Food and dining establishments",
            "icon": "🍽️",
            "is_active": True,
            "created_at": "2024-01-01T00:00:00Z"
        },
        {
            "id": 2,
            "name": "Hotel",
            "name_rw": "Hoteli",
            "name_fr": "Hôtel",
            "slug": "hotel",
            "description": "Accommodation and lodging",
            "icon": "🏨",
            "is_active": True,
            "created_at": "2024-01-01T00:00:00Z"
        },
        {
            "id": 3,
            "name": "Pharmacy",
            "name_rw": "Farumasi",
            "name_fr": "Pharmacie",
            "slug": "pharmacy",
            "description": "Healthcare and medicine",
            "icon": "💊",
            "is_active": True,
            "created_at": "2024-01-01T00:00:00Z"
        },
        {
            "id": 4,
            "name": "Shopping",
            "name_rw": "Guhaha",
            "name_fr": "Shopping",
            "slug": "shopping",
            "description": "Retail and shopping centers",
            "icon": "🛍️",
            "is_active": True,
            "created_at": "2024-01-01T00:00:00Z"
        },
        {
            "id": 5,
            "name": "Beauty Salon",
            "name_rw": "Salon yo kwisana",
            "name_fr": "Salon de beauté",
            "slug": "beauty-salon",
            "description": "Beauty and personal care services",
            "icon": "💄",
            "is_active": True,
            "created_at": "2024-01-01T00:00:00Z"
        },
        {
            "id": 6,
            "name": "Auto Repair",
            "name_rw": "Gusana imodoka",
            "name_fr": "Réparation auto",
            "slug": "auto-repair",
            "description": "Vehicle maintenance and repair",
            "icon": "🔧",
            "is_active": True,
            "created_at": "2024-01-01T00:00:00Z"
        },
        {
            "id": 7,
            "name": "Bank",
            "name_rw": "Banki",
            "name_fr": "Banque",
            "slug": "bank",
            "description": "Financial services",
            "icon": "🏦",
            "is_active": True,
            "created_at": "2024-01-01T00:00:00Z"
        },
        {
            "id": 8,
            "name": "School",
            "name_rw": "Ishuri",
            "name_fr": "École",
            "slug": "school",
            "description": "Educational institutions",
            "icon": "🏫",
            "is_active": True,
            "created_at": "2024-01-01T00:00:00Z"
        },
        {
            "id": 9,
            "name": "Hospital",
            "name_rw": "Hospitali",
            "name_fr": "Hôpital",
            "slug": "hospital",
            "description": "Healthcare facilities",
            "icon": "🏥",
            "is_active": True,
            "created_at": "2024-01-01T00:00:00Z"
        },
        {
            "id": 10,
            "name": "Transport",
            "name_rw": "Ubwikorezi",
            "name_fr": "Transport",
            "slug": "transport",
            "description": "Transportation services",
            "icon": "🚗",
            "is_active": True,
            "created_at": "2024-01-01T00:00:00Z"
        }
    ],
    
    "businesses": [
        {
            "id": 1,
            "name": "Kigali Serena Hotel",
            "slug": "kigali-serena-hotel",
            "category_id": 2,
            "owner_id": 4,
            "description": "Luxury hotel in the heart of Kigali with world-class amenities and service. Perfect for business travelers and tourists.",
            "address": "KN 3 Ave, Kigali City Center",
            "location": {
                "type": "Point",
                "coordinates": [30.0619, -1.9441]
            },
            "phone_number": "+250252597100",
            "email": "reservations@serena.rw",
            "website": "https://www.serenahotels.com/kigali",
            "price_range": 4,
            "is_active": True,
            "is_verified": True,
            "is_featured": True,
            "view_count": 1250,
            "average_rating": 4.8,
            "tags": ["luxury", "business", "conference", "restaurant", "spa"],
            "amenities": ["WiFi", "Restaurant", "Spa", "Gym", "Pool", "Conference Rooms"],
            "verification_notes": "Verified by admin on 2024-01-15",
            "created_at": "2024-01-10T10:00:00Z"
        },
        {
            "id": 2,
            "name": "Heaven Restaurant Kigali",
            "slug": "heaven-restaurant-kigali",
            "category_id": 1,
            "owner_id": 2,
            "description": "Authentic Rwandan cuisine with modern twist. Traditional dishes prepared with fresh local ingredients. Nyama n'ubuki, igikoma, and more!",
            "address": "KG 7 Ave, Kimisagara",
            "location": {
                "type": "Point",
                "coordinates": [30.0588, -1.9606]
            },
            "phone_number": "+250788123456",
            "email": "info@heavenrestaurant.rw",
            "website": "https://heavenrestaurant.rw",
            "price_range": 2,
            "is_active": True,
            "is_verified": True,
            "is_featured": True,
            "view_count": 890,
            "average_rating": 4.6,
            "tags": ["traditional", "local food", "igikoma", "ubuki", "family"],
            "amenities": ["WiFi", "Takeaway", "Delivery", "Parking", "Outdoor Seating"],
            "verification_notes": "Verified after site visit",
            "created_at": "2024-02-15T11:30:00Z"
        },
        {
            "id": 3,
            "name": "Pharmacie Ubuzima",
            "slug": "pharmacie-ubuzima",
            "category_id": 3,
            "owner_id": 5,
            "description": "Pharmacie moderne avec une large gamme de médicaments et produits de santé. Service 24/7 disponible.",
            "address": "Avenue de la Paix, Huye",
            "location": {
                "type": "Point",
                "coordinates": [29.7394, -2.5967]
            },
            "phone_number": "+250788456789",
            "email": "info@ubuzima.rw",
            "website": "https://ubuzima.rw",
            "price_range": 2,
            "is_active": True,
            "is_verified": True,
            "is_featured": False,
            "view_count": 450,
            "average_rating": 4.4,
            "tags": ["pharmacy", "24/7", "health", "medicine", "consultation"],
            "amenities": ["24/7 Service", "Consultation", "Delivery", "Insurance"],
            "verification_notes": "Licensed pharmacy verified",
            "created_at": "2024-03-05T14:15:00Z"
        },
        {
            "id": 4,
            "name": "Kigali City Market",
            "slug": "kigali-city-market",
            "category_id": 4,
            "owner_id": 1,
            "description": "Largest traditional market in Kigali. Fresh produce, textiles, crafts, and everything you need for daily life.",
            "address": "Nyabugogo, Kigali",
            "location": {
                "type": "Point",
                "coordinates": [30.0445, -1.9378]
            },
            "phone_number": "+250788111222",
            "email": "info@kigalimarket.rw",
            "website": None,
            "price_range": 1,
            "is_active": True,
            "is_verified": True,
            "is_featured": True,
            "view_count": 2100,
            "average_rating": 4.2,
            "tags": ["market", "fresh produce", "crafts", "textiles", "traditional"],
            "amenities": ["Parking", "ATM", "Food Court", "Security"],
            "verification_notes": "Public market verified",
            "created_at": "2024-01-20T08:00:00Z"
        },
        {
            "id": 5,
            "name": "Bella Salon & Spa",
            "slug": "bella-salon-spa",
            "category_id": 5,
            "owner_id": 3,
            "description": "Salon de beauté moderne offrant des services complets: coiffure, manucure, pédicure, soins du visage et massage.",
            "address": "KN 82 St, Gasabo",
            "location": {
                "type": "Point",
                "coordinates": [30.1068, -1.9403]
            },
            "phone_number": "+250788234567",
            "email": "bella@beauty.rw",
            "website": "https://bellasalon.rw",
            "price_range": 3,
            "is_active": True,
            "is_verified": True,
            "is_featured": False,
            "view_count": 320,
            "average_rating": 4.7,
            "tags": ["beauty", "spa", "massage", "manicure", "hair"],
            "amenities": ["WiFi", "Appointment Booking", "Parking", "AC"],
            "verification_notes": "Licensed beauty salon",
            "created_at": "2024-03-20T15:45:00Z"
        },
        {
            "id": 6,
            "name": "Virunga Lodge",
            "slug": "virunga-lodge",
            "category_id": 2,
            "owner_id": 4,
            "description": "Eco-lodge near Volcanoes National Park. Perfect base for gorilla trekking with stunning mountain views.",
            "address": "Musanze, Northern Province",
            "location": {
                "type": "Point",
                "coordinates": [29.6357, -1.4969]
            },
            "phone_number": "+250788345678",
            "email": "reservations@virungalodge.rw",
            "website": "https://virungalodge.rw",
            "price_range": 4,
            "is_active": True,
            "is_verified": True,
            "is_featured": True,
            "view_count": 750,
            "average_rating": 4.9,
            "tags": ["eco-lodge", "gorilla trekking", "nature", "mountains", "luxury"],
            "amenities": ["Restaurant", "WiFi", "Tour Guide", "Transport", "Spa"],
            "verification_notes": "Tourism licensed lodge",
            "created_at": "2024-04-10T12:20:00Z"
        },
        {
            "id": 7,
            "name": "Moto Service Plus",
            "slug": "moto-service-plus",
            "category_id": 6,
            "owner_id": 2,
            "description": "Garage ya moto zose - gusana, guhindura amavuta, gusimbura ibice. Service wa mbere mu Kigali.",
            "address": "Remera, Gasabo",
            "location": {
                "type": "Point",
                "coordinates": [30.1127, -1.9242]
            },
            "phone_number": "+250788567890",
            "email": "motoservice@garage.rw",
            "website": None,
            "price_range": 2,
            "is_active": True,
            "is_verified": True,
            "is_featured": False,
            "view_count": 280,
            "average_rating": 4.3,
            "tags": ["auto repair", "motorcycles", "cars", "service", "parts"],
            "amenities": ["Parking", "Waiting Area", "Parts Store", "Towing"],
            "verification_notes": "Licensed auto repair shop",
            "created_at": "2024-04-25T09:15:00Z"
        },
        {
            "id": 8,
            "name": "BK Arena Food Court",
            "slug": "bk-arena-food-court",
            "category_id": 1,
            "owner_id": 1,
            "description": "Modern food court at BK Arena with multiple dining options. Fast food, local cuisine, and international dishes.",
            "address": "BK Arena, Remera",
            "location": {
                "type": "Point",
                "coordinates": [30.1105, -1.9195]
            },
            "phone_number": "+250788999888",
            "email": "foodcourt@bkarena.rw",
            "website": "https://bkarena.rw/dining",
            "price_range": 2,
            "is_active": True,
            "is_verified": True,
            "is_featured": False,
            "view_count": 180,
            "average_rating": 4.1,
            "tags": ["food court", "fast food", "international", "modern", "arena"],
            "amenities": ["WiFi", "AC", "Multiple Options", "Parking", "Events"],
            "verification_notes": "Part of BK Arena complex",
            "created_at": "2024-05-01T16:00:00Z"
        }
    ],
    
    "business_hours": [
        # Kigali Serena Hotel (24/7 reception)
        {"business_id": 1, "day_of_week": 0, "opening_time": "00:00", "closing_time": "23:59", "is_closed": False},
        {"business_id": 1, "day_of_week": 1, "opening_time": "00:00", "closing_time": "23:59", "is_closed": False},
        {"business_id": 1, "day_of_week": 2, "opening_time": "00:00", "closing_time": "23:59", "is_closed": False},
        {"business_id": 1, "day_of_week": 3, "opening_time": "00:00", "closing_time": "23:59", "is_closed": False},
        {"business_id": 1, "day_of_week": 4, "opening_time": "00:00", "closing_time": "23:59", "is_closed": False},
        {"business_id": 1, "day_of_week": 5, "opening_time": "00:00", "closing_time": "23:59", "is_closed": False},
        {"business_id": 1, "day_of_week": 6, "opening_time": "00:00", "closing_time": "23:59", "is_closed": False},
        
        # Heaven Restaurant (Closed Sundays)
        {"business_id": 2, "day_of_week": 0, "opening_time": None, "closing_time": None, "is_closed": True},
        {"business_id": 2, "day_of_week": 1, "opening_time": "11:00", "closing_time": "22:00", "is_closed": False},
        {"business_id": 2, "day_of_week": 2, "opening_time": "11:00", "closing_time": "22:00", "is_closed": False},
        {"business_id": 2, "day_of_week": 3, "opening_time": "11:00", "closing_time": "22:00", "is_closed": False},
        {"business_id": 2, "day_of_week": 4, "opening_time": "11:00", "closing_time": "22:00", "is_closed": False},
        {"business_id": 2, "day_of_week": 5, "opening_time": "11:00", "closing_time": "23:00", "is_closed": False},
        {"business_id": 2, "day_of_week": 6, "opening_time": "11:00", "closing_time": "23:00", "is_closed": False},
        
        # Pharmacie Ubuzima (24/7)
        {"business_id": 3, "day_of_week": 0, "opening_time": "00:00", "closing_time": "23:59", "is_closed": False},
        {"business_id": 3, "day_of_week": 1, "opening_time": "00:00", "closing_time": "23:59", "is_closed": False},
        {"business_id": 3, "day_of_week": 2, "opening_time": "00:00", "closing_time": "23:59", "is_closed": False},
        {"business_id": 3, "day_of_week": 3, "opening_time": "00:00", "closing_time": "23:59", "is_closed": False},
        {"business_id": 3, "day_of_week": 4, "opening_time": "00:00", "closing_time": "23:59", "is_closed": False},
        {"business_id": 3, "day_of_week": 5, "opening_time": "00:00", "closing_time": "23:59", "is_closed": False},
        {"business_id": 3, "day_of_week": 6, "opening_time": "00:00", "closing_time": "23:59", "is_closed": False},
        
        # Kigali City Market
        {"business_id": 4, "day_of_week": 0, "opening_time": "08:00", "closing_time": "16:00", "is_closed": False},
        {"business_id": 4, "day_of_week": 1, "opening_time": "06:00", "closing_time": "18:00", "is_closed": False},
        {"business_id": 4, "day_of_week": 2, "opening_time": "06:00", "closing_time": "18:00", "is_closed": False},
        {"business_id": 4, "day_of_week": 3, "opening_time": "06:00", "closing_time": "18:00", "is_closed": False},
        {"business_id": 4, "day_of_week": 4, "opening_time": "06:00", "closing_time": "18:00", "is_closed": False},
        {"business_id": 4, "day_of_week": 5, "opening_time": "06:00", "closing_time": "18:00", "is_closed": False},
        {"business_id": 4, "day_of_week": 6, "opening_time": "06:00", "closing_time": "18:00", "is_closed": False},
        
        # Bella Salon & Spa (Closed Sundays)
        {"business_id": 5, "day_of_week": 0, "opening_time": None, "closing_time": None, "is_closed": True},
        {"business_id": 5, "day_of_week": 1, "opening_time": "08:00", "closing_time": "19:00", "is_closed": False},
        {"business_id": 5, "day_of_week": 2, "opening_time": "08:00", "closing_time": "19:00", "is_closed": False},
        {"business_id": 5, "day_of_week": 3, "opening_time": "08:00", "closing_time": "19:00", "is_closed": False},
        {"business_id": 5, "day_of_week": 4, "opening_time": "08:00", "closing_time": "19:00", "is_closed": False},
        {"business_id": 5, "day_of_week": 5, "opening_time": "08:00", "closing_time": "20:00", "is_closed": False},
        {"business_id": 5, "day_of_week": 6, "opening_time": "08:00", "closing_time": "20:00", "is_closed": False}
    ],
    
    "business_reviews": [
        {
            "id": 1,
            "business_id": 1,
            "user_id": 3,
            "rating": 5,
            "comment": "Excellent service and beautiful rooms. Staff is very professional and helpful. The restaurant food is amazing!",
            "is_approved": True,
            "is_flagged": False,
            "moderation_notes": None,
            "created_at": "2024-06-01T10:30:00Z"
        },
        {
            "id": 2,
            "business_id": 1,
            "user_id": 5,
            "rating": 5,
            "comment": "Perfect location in city center. Clean, comfortable, and great breakfast. Highly recommended for business travelers.",
            "is_approved": True,
            "is_flagged": False,
            "moderation_notes": None,
            "created_at": "2024-06-15T14:20:00Z"
        },
        {
            "id": 3,
            "business_id": 2,
            "user_id": 4,
            "rating": 5,
            "comment": "Ibiryo byiza cyane! Traditional Rwandan food at its best. Igikoma cyabo ni kimwe mu bimenyereye cyane. Highly recommend!",
            "is_approved": True,
            "is_flagged": False,
            "moderation_notes": None,
            "created_at": "2024-06-20T19:45:00Z"
        },
        {
            "id": 4,
            "business_id": 2,
            "user_id": 1,
            "rating": 4,
            "comment": "Great atmosphere and delicious local dishes. Service could be faster during peak hours but overall excellent experience.",
            "is_approved": True,
            "is_flagged": False,
            "moderation_notes": None,
            "created_at": "2024-07-05T20:15:00Z"
        },
        {
            "id": 5,
            "business_id": 3,
            "user_id": 2,
            "rating": 4,
            "comment": "Pharmacie très bien équipée. Personnel compétent et service rapide. Prix raisonnables. Recommended!",
            "is_approved": True,
            "is_flagged": False,
            "moderation_notes": None,
            "created_at": "2024-07-10T16:30:00Z"
        },
        {
            "id": 6,
            "business_id": 4,
            "user_id": 3,
            "rating": 4,
            "comment": "Great variety of fresh produce and good prices. Can get crowded but that's expected for such a popular market.",
            "is_approved": True,
            "is_flagged": False,
            "moderation_notes": None,
            "created_at": "2024-07-20T11:00:00Z"
        },
        {
            "id": 7,
            "business_id": 5,
            "user_id": 4,
            "rating": 5,
            "comment": "Service exceptionnel! Marie and her team are true professionals. Very clean and modern facilities. Will definitely return!",
            "is_approved": True,
            "is_flagged": False,
            "moderation_notes": None,
            "created_at": "2024-08-01T17:00:00Z"
        },
        {
            "id": 8,
            "business_id": 6,
            "user_id": 2,
            "rating": 5,
            "comment": "Amazing experience! Perfect location for gorilla trekking. Staff arranged everything perfectly. Luxury in the wilderness!",
            "is_approved": True,
            "is_flagged": False,
            "moderation_notes": None,
            "created_at": "2024-08-15T09:30:00Z"
        },
        {
            "id": 9,
            "business_id": 7,
            "user_id": 5,
            "rating": 4,
            "comment": "Good service for motorcycle repairs. Fair prices and quick turnaround. John knows his stuff!",
            "is_approved": True,
            "is_flagged": False,
            "moderation_notes": None,
            "created_at": "2024-08-25T14:45:00Z"
        },
        {
            "id": 10,
            "business_id": 8,
            "user_id": 3,
            "rating": 4,
            "comment": "Convenient location at BK Arena. Good variety of food options. Perfect for events and games.",
            "is_approved": True,
            "is_flagged": False,
            "moderation_notes": None,
            "created_at": "2024-09-01T18:30:00Z"
        }
    ],
    
    "business_claims": [
        {
            "id": 1,
            "business_id": 2,
            "user_id": 2,
            "message": "I am the owner of Heaven Restaurant. This is my business that I opened in February 2024.",
            "proof_documents": "business_license_heaven.pdf",
            "status": "approved",
            "admin_notes": "Business license verified. Ownership confirmed.",
            "processed_by_id": 1,
            "processed_at": "2024-02-20T10:00:00Z",
            "created_at": "2024-02-18T15:30:00Z"
        },
        {
            "id": 2,
            "business_id": 5,
            "user_id": 3,
            "message": "Je suis la propriétaire de Bella Salon & Spa. Voici mon permis d'exploitation.",
            "proof_documents": "salon_license_bella.pdf",
            "status": "approved",
            "admin_notes": "Valid business license provided. Ownership verified.",
            "processed_by_id": 1,
            "processed_at": "2024-03-25T11:15:00Z",
            "created_at": "2024-03-22T09:45:00Z"
        },
        {
            "id": 3,
            "business_id": 7,
            "user_id": 2,
            "message": "Moto Service Plus ni garage yanjye. Nayifunguye muri Mata 2024.",
            "proof_documents": "garage_license.pdf",
            "status": "approved",
            "admin_notes": "License verified. Business owner confirmed.",
            "processed_by_id": 1,
            "processed_at": "2024-04-28T14:20:00Z",
            "created_at": "2024-04-26T16:00:00Z"
        }
    ],
    
    "business_analytics": [
        {
            "id": 1,
            "business_id": 1,
            "date": "2024-09-01",
            "views": 145,
            "clicks": 32,
            "calls": 8,
            "directions": 15,
            "reviews_count": 2,
            "average_rating": 5.0
        },
        {
            "id": 2,
            "business_id": 2,
            "date": "2024-09-01",
            "views": 98,
            "clicks": 28,
            "calls": 12,
            "directions": 8,
            "reviews_count": 2,
            "average_rating": 4.5
        },
        {
            "id": 3,
            "business_id": 3,
            "date": "2024-09-01",
            "views": 67,
            "clicks": 15,
            "calls": 6,
            "directions": 3,
            "reviews_count": 1,
            "average_rating": 4.0
        },
        {
            "id": 4,
            "business_id": 4,
            "date": "2024-09-01",
            "views": 234,
            "clicks": 45,
            "calls": 2,
            "directions": 25,
            "reviews_count": 1,
            "average_rating": 4.0
        },
        {
            "id": 5,
            "business_id": 5,
            "date": "2024-09-01",
            "views": 42,
            "clicks": 12,
            "calls": 7,
            "directions": 4,
            "reviews_count": 1,
            "average_rating": 5.0
        }
    ]
}

# Export the data for easy import
if __name__ == "__main__":
    # Pretty print the JSON for review
    print(json.dumps(SAMPLE_DATABASE_DATA, indent=2, ensure_ascii=False))
