"""
Celery configuration for BusiMap Rwanda
Production-ready task queue setup
"""

import os
from celery import Celery

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'busimap_core.settings')

app = Celery('busimap_rwanda')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

@app.task(bind=True)
def debug_task(self):
    """Debug task for testing Celery setup"""
    print(f'Request: {self.request!r}')

# Celery Beat Schedule for periodic tasks
app.conf.beat_schedule = {
    'update_business_analytics': {
        'task': 'apps.analytics.tasks.update_business_analytics',
        'schedule': 3600.0,  # Every hour
    },
    'cleanup_expired_sessions': {
        'task': 'apps.common.tasks.cleanup_expired_sessions',
        'schedule': 86400.0,  # Every day
    },
    'refresh_search_cache': {
        'task': 'apps.search.tasks.refresh_search_cache',
        'schedule': 1800.0,  # Every 30 minutes
    },
    'send_notification_digest': {
        'task': 'apps.notifications.tasks.send_notification_digest',
        'schedule': 21600.0,  # Every 6 hours
    },
}
