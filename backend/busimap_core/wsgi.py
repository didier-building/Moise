"""
WSGI config for BusiMap Rwanda project.
Production-ready WSGI configuration
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'busimap_core.settings')

application = get_wsgi_application()
