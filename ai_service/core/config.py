"""
BusiMap Rwanda - AI Service Configuration
Professional configuration management for production deployment
"""

from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    """
    Application settings with environment variable support
    """
    
    # Application Settings
    app_name: str = "BusiMap Rwanda AI Service"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Server Settings
    host: str = "0.0.0.0"
    port: int = 8001
    workers: int = 2
    
    # Database Settings
    database_url: str = "postgresql://busimap_admin:secure_password_2024@database:5432/busimap_rwanda"
    
    # Redis Settings
    redis_url: str = "redis://:redis_secure_2024@redis_cache:6379/2"
    redis_host: str = "redis_cache"
    redis_port: int = 6379
    redis_password: str = "redis_secure_2024"
    redis_db: int = 2
    
    # AI Model Settings
    model_cache_dir: str = "/app/models"
    huggingface_cache_dir: str = "/app/models/huggingface"
    sentence_transformer_model: str = "sentence-transformers/multilingual-MiniLM-L12-v2"
    language_model: str = "xlm-roberta-base"
    classification_model: str = "distilbert-base-multilingual-cased"
    
    # Search Settings
    max_search_results: int = 50
    default_search_radius_km: float = 10.0
    search_cache_ttl: int = 300  # 5 minutes
    
    # Language Settings
    supported_languages: List[str] = ["kinyarwanda", "english", "french"]
    default_language: str = "kinyarwanda"
    
    # Performance Settings
    model_batch_size: int = 32
    max_concurrent_requests: int = 100
    request_timeout: int = 30
    
    # Caching Settings
    cache_ttl_search: int = 300
    cache_ttl_conversation: int = 600
    cache_ttl_recommendations: int = 1800
    
    # Logging Settings
    log_level: str = "INFO"
    log_file: str = "/app/logs/ai_service.log"
    
    # Security Settings
    api_key_header: str = "X-API-Key"
    allowed_origins: List[str] = ["*"]
    
    # Rwanda-specific Settings
    rwanda_provinces: List[str] = [
        "Kigali City", "Eastern Province", "Northern Province",
        "Southern Province", "Western Province"
    ]
    
    # Business Categories (Rwanda-specific)
    business_categories: List[str] = [
        "restaurants", "healthcare", "shopping", "services",
        "entertainment", "transportation", "education", "technology",
        "agriculture", "manufacturing", "finance", "tourism"
    ]
    
    # Intent Recognition Settings
    intent_confidence_threshold: float = 0.7
    entity_confidence_threshold: float = 0.6
    
    # Recommendation Settings
    recommendation_algorithm: str = "hybrid"  # collaborative, content, hybrid
    min_recommendations: int = 5
    max_recommendations: int = 20
    
    # Monitoring Settings
    enable_metrics: bool = True
    metrics_port: int = 8002
    health_check_interval: int = 30
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """
    Get application settings (singleton pattern)
    """
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


# Rwanda-specific configuration data
RWANDA_LOCATION_DATA = {
    "provinces": {
        "kigali": {
            "name": "Kigali City",
            "districts": ["Nyarugenge", "Gasabo", "Kicukiro"],
            "center": {"lat": -1.9441, "lng": 30.0619}
        },
        "eastern": {
            "name": "Eastern Province",
            "districts": [
                "Bugesera", "Gatsibo", "Kayonza", "Kirehe",
                "Ngoma", "Nyagatare", "Rwamagana"
            ],
            "center": {"lat": -2.1, "lng": 30.8}
        },
        "northern": {
            "name": "Northern Province", 
            "districts": ["Gicumbi", "Musanze", "Burera", "Gakenke", "Rulindo"],
            "center": {"lat": -1.7, "lng": 29.8}
        },
        "southern": {
            "name": "Southern Province",
            "districts": [
                "Gisagara", "Huye", "Kamonyi", "Muhanga",
                "Nyamagabe", "Nyanza", "Nyaruguru", "Ruhango"
            ],
            "center": {"lat": -2.6, "lng": 29.7}
        },
        "western": {
            "name": "Western Province",
            "districts": [
                "Karongi", "Ngororero", "Nyabihu", "Nyamasheke",
                "Rubavu", "Rusizi", "Rutsiro"
            ],
            "center": {"lat": -2.3, "lng": 29.3}
        }
    }
}

# Business search keywords in multiple languages
BUSINESS_KEYWORDS = {
    "kinyarwanda": {
        "food": ["ibiryo", "kurya", "restaurant", "hotel", "igikoni"],
        "health": ["ubuvuzi", "pharmacy", "clinic", "hospital", "umuganga"],
        "shopping": ["kugura", "shop", "market", "store", "duka"],
        "transport": ["transport", "bus", "moto", "taxi", "urugendo"],
        "entertainment": ["kwinezeza", "cinema", "bar", "disco", "sport"],
        "education": ["amashuri", "school", "university", "training", "kwiga"],
        "finance": ["bank", "amafaranga", "credit", "loan", "sacco"],
        "technology": ["technology", "computer", "internet", "software"]
    },
    "english": {
        "food": ["food", "restaurant", "eat", "dining", "meal", "cuisine"],
        "health": ["health", "medical", "pharmacy", "doctor", "clinic", "hospital"],
        "shopping": ["shop", "store", "buy", "market", "retail", "purchase"],
        "transport": ["transport", "bus", "taxi", "travel", "commute"],
        "entertainment": ["entertainment", "fun", "cinema", "bar", "sports"],
        "education": ["education", "school", "university", "training", "learn"],
        "finance": ["bank", "money", "finance", "credit", "loan", "savings"],
        "technology": ["technology", "computer", "internet", "software", "IT"]
    },
    "french": {
        "food": ["nourriture", "restaurant", "manger", "repas", "cuisine"],
        "health": ["santé", "médical", "pharmacie", "médecin", "clinique", "hôpital"],
        "shopping": ["magasin", "acheter", "marché", "commerce", "vente"],
        "transport": ["transport", "bus", "taxi", "voyage", "déplacement"],
        "entertainment": ["divertissement", "cinéma", "bar", "sport", "loisir"],
        "education": ["éducation", "école", "université", "formation", "apprendre"],
        "finance": ["banque", "argent", "finance", "crédit", "prêt", "épargne"],
        "technology": ["technologie", "ordinateur", "internet", "logiciel"]
    }
}

# Intent patterns for conversation AI
INTENT_PATTERNS = {
    "search_business": [
        "where can i find", "looking for", "need to find", "want to buy",
        "ndashaka", "hari iki", "nabona he", "ndakeneye"
    ],
    "get_directions": [
        "how to get to", "directions to", "way to", "route to",
        "njya gute", "inzira", "kugera"
    ],
    "business_hours": [
        "what time", "when open", "hours", "schedule",
        "saa zingahe", "birafungura ryari", "amahoro"
    ],
    "price_inquiry": [
        "how much", "cost", "price", "expensive", "cheap",
        "angahe", "igiciro", "amafaranga"
    ],
    "recommendation": [
        "recommend", "suggest", "best", "good", "quality",
        "mbyemeza", "byiza", "uziko", "mwiza"
    ]
}
