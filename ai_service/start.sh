#!/bin/bash

# BusiMap Rwanda AI Service Startup Script
# Professional startup with model loading and health checks

set -e

echo "🤖 Starting BusiMap Rwanda AI Service..."

# Wait for dependencies
echo "⏳ Waiting for database and cache..."
python -c "
import time
import sys
import psycopg2
import redis
from sqlalchemy import create_engine

# Wait for database
db_ready = False
for i in range(30):
    try:
        engine = create_engine('postgresql://busimap_admin:secure_password_2024@database:5432/busimap_rwanda')
        conn = engine.connect()
        conn.close()
        db_ready = True
        break
    except:
        time.sleep(2)

if not db_ready:
    print('Database not ready')
    sys.exit(1)

# Wait for Redis
redis_ready = False
for i in range(30):
    try:
        r = redis.Redis(host='redis_cache', port=6379, password='redis_secure_2024', db=2)
        r.ping()
        redis_ready = True
        break
    except:
        time.sleep(2)

if not redis_ready:
    print('Redis not ready')
    sys.exit(1)

print('Dependencies ready!')
"

# Download and cache AI models
echo "📦 Loading AI models..."
python scripts/load_models.py

# Start the FastAPI server
echo "🚀 Starting AI service server..."
exec uvicorn main:app \
    --host 0.0.0.0 \
    --port 8001 \
    --workers 2 \
    --loop uvloop \
    --http httptools \
    --log-level info \
    --access-log \
    --use-colors
