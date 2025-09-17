"""
BusiMap Rwanda - Management Commands
Production utilities for system management
"""

import os
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db.models import Count, Avg
from django.core.mail import send_mail
from django.conf import settings

from businesses.models import (
    Business, BusinessCategory, BusinessReview, 
    BusinessAnalytics, BusinessClaim
)

User = get_user_model()
logger = logging.getLogger(__name__)


class Command(BaseCommand):
    """Base command with common utilities"""
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be done without making changes'
        )
    
    def log_info(self, message: str):
        """Log info message"""
        self.stdout.write(self.style.SUCCESS(message))
        logger.info(message)
    
    def log_warning(self, message: str):
        """Log warning message"""
        self.stdout.write(self.style.WARNING(message))
        logger.warning(message)
    
    def log_error(self, message: str):
        """Log error message"""
        self.stdout.write(self.style.ERROR(message))
        logger.error(message)


class UpdateAnalyticsCommand(Command):
    """Update business analytics data"""
    
    help = 'Update business analytics and generate reports'
    
    def add_arguments(self, parser):
        super().add_arguments(parser)
        parser.add_argument(
            '--days',
            type=int,
            default=30,
            help='Number of days to analyze'
        )
    
    def handle(self, *args, **options):
        """Execute analytics update"""
        dry_run = options['dry_run']
        days = options['days']
        
        self.log_info(f"Starting analytics update for last {days} days")
        
        # Get businesses that need analytics update
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=days)
        
        businesses = Business.objects.filter(
            is_active=True,
            created_at__date__lte=end_date
        )
        
        updated_count = 0
        
        for business in businesses:
            try:
                # Calculate analytics for this business
                analytics_data = self._calculate_business_analytics(
                    business, start_date, end_date
                )
                
                if not dry_run:
                    # Update or create analytics record
                    analytics, created = BusinessAnalytics.objects.update_or_create(
                        business=business,
                        date=end_date,
                        defaults=analytics_data
                    )
                    
                updated_count += 1
                
                if updated_count % 100 == 0:
                    self.log_info(f"Processed {updated_count} businesses...")
                    
            except Exception as e:
                self.log_error(f"Error processing business {business.id}: {str(e)}")
        
        self.log_info(f"Analytics update completed. Processed {updated_count} businesses.")
    
    def _calculate_business_analytics(self, business: Business, start_date, end_date) -> Dict:
        """Calculate analytics for a business"""
        # In a real implementation, you would track these metrics
        # For now, we'll simulate some data
        
        reviews_count = business.reviews.filter(
            created_at__date__gte=start_date,
            created_at__date__lte=end_date
        ).count()
        
        avg_rating = business.reviews.filter(
            created_at__date__gte=start_date,
            created_at__date__lte=end_date,
            is_approved=True
        ).aggregate(avg_rating=Avg('rating'))['avg_rating'] or 0
        
        # Simulate view metrics (in production, track actual views)
        views = min(reviews_count * 10 + 50, 1000)
        clicks = min(views // 4, 200)
        calls = min(clicks // 10, 20)
        directions = min(clicks // 5, 40)
        
        return {
            'views': views,
            'clicks': clicks,
            'calls': calls,
            'directions': directions,
            'reviews_count': reviews_count,
            'average_rating': avg_rating
        }


class CleanupDataCommand(Command):
    """Clean up old and invalid data"""
    
    help = 'Clean up old data and maintain database health'
    
    def add_arguments(self, parser):
        super().add_arguments(parser)
        parser.add_argument(
            '--days',
            type=int,
            default=365,
            help='Remove data older than this many days'
        )
    
    def handle(self, *args, **options):
        """Execute data cleanup"""
        dry_run = options['dry_run']
        days = options['days']
        
        cutoff_date = timezone.now() - timedelta(days=days)
        
        self.log_info(f"Starting data cleanup for data older than {days} days")
        
        # Clean up old analytics data
        old_analytics = BusinessAnalytics.objects.filter(
            date__lt=cutoff_date.date()
        )
        
        if not dry_run:
            deleted_count = old_analytics.delete()[0]
            self.log_info(f"Deleted {deleted_count} old analytics records")
        else:
            self.log_info(f"Would delete {old_analytics.count()} old analytics records")
        
        # Clean up inactive users with no businesses or reviews
        inactive_users = User.objects.filter(
            is_active=False,
            last_login__lt=cutoff_date,
            owned_businesses__isnull=True,
            reviews__isnull=True
        ).distinct()
        
        if not dry_run:
            deleted_count = inactive_users.delete()[0]
            self.log_info(f"Deleted {deleted_count} inactive users")
        else:
            self.log_info(f"Would delete {inactive_users.count()} inactive users")
        
        # Clean up spam/rejected reviews
        spam_reviews = BusinessReview.objects.filter(
            is_approved=False,
            is_flagged=True,
            created_at__lt=cutoff_date
        )
        
        if not dry_run:
            deleted_count = spam_reviews.delete()[0]
            self.log_info(f"Deleted {deleted_count} spam reviews")
        else:
            self.log_info(f"Would delete {spam_reviews.count()} spam reviews")
        
        self.log_info("Data cleanup completed")


class GenerateReportCommand(Command):
    """Generate system reports"""
    
    help = 'Generate comprehensive system reports'
    
    def add_arguments(self, parser):
        super().add_arguments(parser)
        parser.add_argument(
            '--type',
            choices=['daily', 'weekly', 'monthly'],
            default='daily',
            help='Type of report to generate'
        )
        parser.add_argument(
            '--email',
            help='Email address to send report to'
        )
    
    def handle(self, *args, **options):
        """Generate and send reports"""
        report_type = options['type']
        email = options['email']
        
        self.log_info(f"Generating {report_type} report")
        
        # Generate report data
        report_data = self._generate_report_data(report_type)
        
        # Format report
        report_content = self._format_report(report_data, report_type)
        
        # Save report to file
        report_filename = f"busimap_report_{report_type}_{datetime.now().strftime('%Y%m%d')}.txt"
        report_path = os.path.join(settings.MEDIA_ROOT, 'reports', report_filename)
        
        os.makedirs(os.path.dirname(report_path), exist_ok=True)
        
        with open(report_path, 'w') as f:
            f.write(report_content)
        
        self.log_info(f"Report saved to {report_path}")
        
        # Send email if requested
        if email:
            self._send_report_email(email, report_content, report_type)
    
    def _generate_report_data(self, report_type: str) -> Dict[str, Any]:
        """Generate report data based on type"""
        now = timezone.now()
        
        if report_type == 'daily':
            start_date = now - timedelta(days=1)
        elif report_type == 'weekly':
            start_date = now - timedelta(days=7)
        else:  # monthly
            start_date = now - timedelta(days=30)
        
        return {
            'period': f"{start_date.strftime('%Y-%m-%d')} to {now.strftime('%Y-%m-%d')}",
            'total_businesses': Business.objects.filter(is_active=True).count(),
            'new_businesses': Business.objects.filter(
                created_at__gte=start_date,
                is_active=True
            ).count(),
            'total_users': User.objects.filter(is_active=True).count(),
            'new_users': User.objects.filter(
                date_joined__gte=start_date,
                is_active=True
            ).count(),
            'total_reviews': BusinessReview.objects.filter(is_approved=True).count(),
            'new_reviews': BusinessReview.objects.filter(
                created_at__gte=start_date,
                is_approved=True
            ).count(),
            'pending_claims': BusinessClaim.objects.filter(status='pending').count(),
            'category_stats': BusinessCategory.objects.annotate(
                business_count=Count('businesses', filter=Q(businesses__is_active=True))
            ).order_by('-business_count')[:10],
            'top_businesses': Business.objects.filter(
                is_active=True,
                average_rating__isnull=False
            ).order_by('-average_rating')[:10]
        }
    
    def _format_report(self, data: Dict[str, Any], report_type: str) -> str:
        """Format report data into readable text"""
        report = f"""
BusiMap Rwanda - {report_type.title()} Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Period: {data['period']}

=== SUMMARY STATISTICS ===
Total Active Businesses: {data['total_businesses']}
New Businesses: {data['new_businesses']}
Total Active Users: {data['total_users']}
New Users: {data['new_users']}
Total Approved Reviews: {data['total_reviews']}
New Reviews: {data['new_reviews']}
Pending Business Claims: {data['pending_claims']}

=== TOP BUSINESS CATEGORIES ===
"""
        
        for i, category in enumerate(data['category_stats'], 1):
            report += f"{i}. {category.name}: {category.business_count} businesses\n"
        
        report += "\n=== TOP RATED BUSINESSES ===\n"
        
        for i, business in enumerate(data['top_businesses'], 1):
            report += f"{i}. {business.name}: {business.average_rating:.1f}/5.0\n"
        
        return report
    
    def _send_report_email(self, email: str, content: str, report_type: str):
        """Send report via email"""
        try:
            send_mail(
                subject=f'BusiMap Rwanda {report_type.title()} Report',
                message=content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False
            )
            self.log_info(f"Report sent to {email}")
        except Exception as e:
            self.log_error(f"Failed to send email: {str(e)}")


class SeedDatabaseCommand(Command):
    """Seed database with sample data for development"""
    
    help = 'Seed database with sample data for testing'
    
    def add_arguments(self, parser):
        super().add_arguments(parser)
        parser.add_argument(
            '--count',
            type=int,
            default=50,
            help='Number of sample businesses to create'
        )
    
    def handle(self, *args, **options):
        """Create sample data"""
        dry_run = options['dry_run']
        count = options['count']
        
        if not dry_run:
            self.log_info(f"Creating {count} sample businesses")
            self._create_sample_data(count)
            self.log_info("Sample data creation completed")
        else:
            self.log_info(f"Would create {count} sample businesses")
    
    def _create_sample_data(self, count: int):
        """Create sample businesses and related data"""
        from django.contrib.gis.geos import Point
        import random
        
        # Sample data
        business_names = [
            'Kigali Coffee House', 'Rwanda Restaurant', 'Musanze Lodge',
            'Volcanoes Hotel', 'Lake Kivu Resort', 'Butare Pharmacy',
            'City Center Mall', 'Umuganda Restaurant', 'Rwandan Crafts',
            'Mountain View Hotel'
        ]
        
        descriptions = [
            'A wonderful place with great service',
            'Traditional Rwandan cuisine and hospitality',
            'Modern facilities with local charm',
            'Perfect for business and leisure travelers',
            'Authentic experience in beautiful surroundings'
        ]
        
        # Get or create categories
        categories = list(BusinessCategory.objects.all())
        if not categories:
            categories = [
                BusinessCategory.objects.create(name='Restaurant', description='Food and dining'),
                BusinessCategory.objects.create(name='Hotel', description='Accommodation'),
                BusinessCategory.objects.create(name='Pharmacy', description='Healthcare'),
                BusinessCategory.objects.create(name='Shopping', description='Retail and shopping'),
            ]
        
        # Create sample user
        user, created = User.objects.get_or_create(
            username='sampleowner',
            defaults={
                'email': 'sample@busimap.rw',
                'first_name': 'Sample',
                'last_name': 'Owner'
            }
        )
        
        # Create businesses
        for i in range(count):
            # Random location in Rwanda
            lat = random.uniform(-2.5, -1.0)  # Rwanda latitude range
            lng = random.uniform(28.8, 30.9)   # Rwanda longitude range
            
            business = Business.objects.create(
                name=f"{random.choice(business_names)} {i+1}",
                category=random.choice(categories),
                owner=user,
                description=random.choice(descriptions),
                location=Point(lng, lat),
                address=f"Street {i+1}, Kigali, Rwanda",
                phone_number=f"+25078812345{i%10}",
                price_range=random.randint(1, 4),
                is_active=True,
                is_verified=random.choice([True, False])
            )
            
            # Create sample reviews
            for j in range(random.randint(1, 5)):
                reviewer, _ = User.objects.get_or_create(
                    username=f'reviewer{i}_{j}',
                    defaults={'email': f'reviewer{i}_{j}@test.com'}
                )
                
                BusinessReview.objects.create(
                    business=business,
                    user=reviewer,
                    rating=random.randint(3, 5),
                    comment=f"Great experience at {business.name}!",
                    is_approved=True
                )


# Export commands for management
__all__ = [
    'UpdateAnalyticsCommand',
    'CleanupDataCommand', 
    'GenerateReportCommand',
    'SeedDatabaseCommand'
]
