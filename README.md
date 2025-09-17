# 🇷🇼 BusiMap Rwanda - AI-Powered Business Discovery Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python Version](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![Django Version](https://img.shields.io/badge/Django-4.2+-green.svg)](https://djangoproject.com)
[![AI Powered](https://img.shields.io/badge/AI-Powered-purple.svg)](https://huggingface.co/transformers)

> **Revolutionary AI-powered platform for discovering and connecting with businesses across Rwanda. Built with cutting-edge technology for investors and scalability.**

## 🌟 Project Overview

BusiMap Rwanda is a comprehensive, investor-ready platform that transforms how people discover, review, and interact with businesses in Rwanda. Leveraging advanced AI technologies, the platform provides intelligent business recommendations, multilingual support, and sophisticated analytics.

### 🎯 Key Value Propositions

- **🤖 Advanced AI**: ChatGPT-level conversational AI with Rwanda-specific business intelligence
- **🌍 Multilingual**: Full support for English, Kinyarwanda, and French
- **📍 Location-Aware**: Sophisticated geospatial search and mapping
- **📊 Analytics-Driven**: Comprehensive business intelligence and insights
- **🏢 Investor-Ready**: Production-grade architecture with enterprise features
- **📱 Mobile-First**: Complete RESTful APIs for mobile and web applications

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Git
- 4GB+ RAM
- 10GB+ disk space

### One-Command Deployment

```bash
# Clone the repository
git clone https://github.com/your-org/busimap-rwanda.git
cd busimap-rwanda

# Deploy complete system
chmod +x deploy.sh
./deploy.sh
```

### Manual Setup

```bash
# Start all services
docker-compose up -d

# Run migrations
docker-compose exec backend python manage.py migrate

# Create superuser
docker-compose exec backend python manage.py createsuperuser

# Seed categories
docker-compose exec backend python manage.py seed_categories
```

## 🏗️ Architecture Overview

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Nginx Proxy   │    │   Django API    │    │   AI Service    │
│   Port: 80      │◄──►│   Port: 8000    │◄──►│   Port: 8001    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │                        │
                              ▼                        ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   PostgreSQL    │    │     Redis       │    │  AI Models      │
│   Port: 5432    │    │   Port: 6379    │    │  (Transformers) │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Technology Stack

**Backend**
- **Django 4.2+**: High-performance web framework
- **Django REST Framework**: Professional API development
- **PostgreSQL + PostGIS**: Advanced geospatial database
- **Redis**: High-performance caching and sessions
- **Celery**: Distributed task processing

**AI & Machine Learning**
- **Hugging Face Transformers**: State-of-the-art NLP models
- **Sentence Transformers**: Semantic search capabilities
- **spaCy**: Advanced language processing
- **NLTK**: Natural language toolkit
- **FastAPI**: High-performance AI service API

**Infrastructure**
- **Docker**: Containerized deployment
- **Nginx**: High-performance reverse proxy
- **Gunicorn**: WSGI HTTP server
- **Spectacular**: API documentation

## 📁 Project Structure

```
busimap-rwanda/
├── 🐳 docker-compose.yml          # Complete multi-service setup
├── 📋 requirements.txt            # Python dependencies
├── 🚀 deploy.sh                   # One-command deployment
├── 📖 README.md                   # This file
│
├── backend/                       # Django application
│   ├── 🏢 apps/businesses/        # Business management
│   │   ├── models.py              # Business data models
│   │   ├── serializers.py         # API serializers
│   │   ├── views.py               # API endpoints
│   │   ├── review_models.py       # Review system
│   │   ├── admin.py               # Admin interface
│   │   └── management/commands/   # Management commands
│   │
│   ├── 👤 apps/users/             # User management
│   ├── 🗺️ apps/common/            # Shared utilities
│   └── ⚙️ busimap_core/           # Core configuration
│
├── ai_service/                    # AI microservice
│   ├── main.py                    # FastAPI application
│   ├── services/                  # AI services
│   │   ├── search_engine.py       # Intelligent search
│   │   ├── conversation.py        # Chat AI
│   │   ├── recommendations.py     # AI recommendations
│   │   └── model_manager.py       # Model management
│   └── requirements.txt           # AI dependencies
│
└── nginx/                         # Reverse proxy config
    └── nginx.conf                 # Production configuration
```

## 🔥 Key Features

### 🤖 AI-Powered Intelligence

**Conversational Search**
```python
# Natural language business discovery
"Find me a good traditional Rwandan restaurant near Kigali Convention Centre"
"I need a pharmacy that's open late in Kimisagara"
"Show me tech companies hiring software developers"
```

**Smart Recommendations**
- Personalized business suggestions
- Context-aware search results
- Behavioral pattern analysis
- Location-based intelligence

### 🌍 Multilingual Support

- **English**: Full feature support
- **Kinyarwanda**: Native language integration
- **French**: Complete francophone experience

### 📍 Advanced Geospatial Features

- Real-time location-based search
- Distance calculations and routing
- Administrative boundary awareness
- Interactive mapping integration

### 📊 Business Intelligence

**For Business Owners**
- Comprehensive analytics dashboard
- Customer review insights
- Performance metrics
- Competitor analysis

**For Platform Administrators**
- User engagement analytics
- Business growth tracking
- Revenue optimization
- Market trend analysis

## 🔗 API Endpoints

### Business Discovery
```
GET /api/v1/businesses/                    # List businesses
GET /api/v1/businesses/search/             # Intelligent search
GET /api/v1/businesses/nearby/             # Location-based discovery
GET /api/v1/businesses/{slug}/             # Business details
POST /api/v1/businesses/                   # Create business
```

### AI Services
```
POST /api/v1/ai/search/                    # AI-powered search
POST /api/v1/ai/conversation/              # Chat with AI
GET /api/v1/ai/recommendations/            # Get recommendations
POST /api/v1/ai/analyze/intent/            # Intent analysis
```

### Reviews & Ratings
```
GET /api/v1/businesses/{slug}/reviews/     # List reviews
POST /api/v1/businesses/{slug}/reviews/    # Create review
POST /api/v1/reviews/{id}/helpful/         # Vote helpful
POST /api/v1/reviews/{id}/respond/         # Business response
```

### User Management
```
POST /api/v1/auth/register/                # User registration
POST /api/v1/auth/login/                   # User login
GET /api/v1/users/profile/                 # User profile
PUT /api/v1/users/profile/                 # Update profile
```

## 🔧 Configuration

### Environment Variables

```bash
# Django Settings
DEBUG=False
SECRET_KEY=your-secret-key
ALLOWED_HOSTS=localhost,127.0.0.1,yourdomain.com

# Database
DATABASE_URL=postgresql://user:pass@db:5432/busimap_rwanda

# Redis
REDIS_URL=redis://redis:6379/0

# AI Service
AI_SERVICE_URL=http://ai_service:8000

# Email Configuration
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# File Storage (Production)
AWS_ACCESS_KEY_ID=your-aws-key
AWS_SECRET_ACCESS_KEY=your-aws-secret
AWS_STORAGE_BUCKET_NAME=busimap-rwanda
```

### Production Deployment

```bash
# Production environment
cp .env.example .env.production
# Edit .env.production with production values

# Deploy to production
docker-compose -f docker-compose.prod.yml up -d
```

## 📊 Performance & Scalability

### Optimizations Implemented

- **Database**: Connection pooling, query optimization, indexes
- **Caching**: Multi-level Redis caching strategy
- **API**: Pagination, filtering, field selection
- **AI**: Model caching, batch processing
- **Static Files**: CDN-ready asset management

### Scalability Features

- **Horizontal Scaling**: Microservice architecture
- **Load Balancing**: Nginx reverse proxy
- **Database Sharding**: Ready for horizontal partitioning
- **Caching Strategy**: Redis cluster support
- **API Rate Limiting**: DDoS protection

## 🧪 Testing

```bash
# Run all tests
docker-compose exec backend python manage.py test

# Run specific app tests
docker-compose exec backend python manage.py test apps.businesses

# Run with coverage
docker-compose exec backend coverage run --source='.' manage.py test
docker-compose exec backend coverage report
```

## 📈 Monitoring & Analytics

### Built-in Monitoring

- **Health Checks**: Endpoint monitoring
- **Performance Metrics**: Response time tracking
- **Error Logging**: Comprehensive error tracking
- **User Analytics**: Engagement metrics

### Production Monitoring

```bash
# View logs
docker-compose logs -f backend
docker-compose logs -f ai_service

# Monitor performance
docker stats

# Database monitoring
docker-compose exec db psql -U postgres -c "SELECT * FROM pg_stat_activity;"
```

## 🔒 Security Features

### Authentication & Authorization
- JWT-based authentication
- Role-based access control
- Rate limiting
- CORS configuration

### Data Protection
- Password hashing (Argon2)
- SQL injection prevention
- XSS protection
- CSRF protection

### Production Security
- HTTPS enforcement
- Security headers
- Environment isolation
- Audit logging

## 🤝 Contributing

### Development Setup

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run pre-commit hooks
pre-commit install

# Code formatting
black .
isort .
flake8 .
```

### Code Style
- **Python**: Black + isort + flake8
- **Documentation**: Google-style docstrings
- **Testing**: Django TestCase + pytest
- **Git**: Conventional commits

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Team & Support

### Core Team
- **Lead Developer**: AI & Backend Architecture
- **Frontend Developer**: React/Mobile Development
- **DevOps Engineer**: Infrastructure & Deployment
- **Product Manager**: Business Strategy

### Support & Contact

- **Email**: info@busimap.rw
- **Documentation**: [docs.busimap.rw](https://docs.busimap.rw)
- **API Reference**: [api.busimap.rw](https://api.busimap.rw)
- **GitHub Issues**: [github.com/busimap-rwanda/issues](https://github.com/busimap-rwanda/busimap/issues)

## 🎯 Roadmap

### Q1 2024
- [x] Core platform development
- [x] AI integration
- [x] Multilingual support
- [x] Basic business features

### Q2 2024
- [ ] Mobile applications (iOS/Android)
- [ ] Advanced analytics dashboard
- [ ] Payment integration
- [ ] Social features

### Q3 2024
- [ ] Machine learning recommendations
- [ ] Voice search capabilities
- [ ] Augmented reality features
- [ ] Enterprise partnerships

### Q4 2024
- [ ] International expansion
- [ ] Advanced AI features
- [ ] Blockchain integration
- [ ] IoT business services

## 🏆 Achievements

- ✅ **Production-Ready**: Enterprise-grade architecture
- ✅ **AI-Powered**: Advanced machine learning integration
- ✅ **Scalable**: Microservice-based design
- ✅ **Investor-Ready**: Professional codebase and documentation
- ✅ **Rwanda-Specific**: Localized for Rwandan market
- ✅ **Multilingual**: Complete language support

---

**Built with ❤️ for Rwanda's digital transformation**

*Empowering businesses, connecting communities, driving economic growth through technology.*
