# AI Service Dockerfile for BusiMap Rwanda
FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONPATH=/app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    libpq-dev \
    libgdal-dev \
    gdal-bin \
    libproj-dev \
    libgeos-dev \
    && rm -rf /var/lib/apt/lists/*

# Create application directory
WORKDIR /app

# Create non-root user
RUN groupadd -r aiservice && useradd -r -g aiservice aiservice_user

# Copy requirements and install Python dependencies
COPY requirements.txt /app/
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Download required language models and data
RUN python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet')"
RUN python -c "import spacy; spacy.cli.download('en_core_web_sm')"

# Copy application code
COPY . /app/

# Create necessary directories
RUN mkdir -p /app/models /app/logs /app/cache

# Set proper permissions
RUN chown -R aiservice_user:aiservice /app
RUN chmod +x /app/start.sh

# Expose port
EXPOSE 8001

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8001/health/ || exit 1

# Switch to non-root user
USER aiservice_user

# Start command
CMD ["./start.sh"]
