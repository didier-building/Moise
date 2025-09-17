#!/bin/bash

# BusiMap Rwanda Production Entrypoint Script
# This script handles Django initialization and startup

set -e

echo "🚀 Starting BusiMap Rwanda Django API..."

# Wait for database to be ready
echo "⏳ Waiting for database connection..."
python manage.py wait_for_db

# Run database migrations
echo "📊 Running database migrations..."
python manage.py migrate --noinput

# Collect static files
echo "📁 Collecting static files..."
python manage.py collectstatic --noinput --clear

# Create superuser if it doesn't exist
echo "👤 Creating superuser if needed..."
python manage.py create_superuser_if_not_exists

# Load initial data
echo "📝 Loading initial data..."
python manage.py load_initial_data

# Start Gunicorn server
echo "🌟 Starting Gunicorn server..."
exec gunicorn busimap_core.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 3 \
    --worker-class gevent \
    --worker-connections 1000 \
    --max-requests 1000 \
    --max-requests-jitter 100 \
    --timeout 30 \
    --keep-alive 2 \
    --log-level info \
    --log-file - \
    --access-logfile - \
    --error-logfile -
