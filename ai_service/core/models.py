"""
BusiMap Rwanda - AI Service Data Models
Pydantic models for API requests and responses
"""

from pydantic import BaseModel, Field, validator
from typing import List, Dict, Optional, Any, Union
from datetime import datetime
from enum import Enum


class LanguageEnum(str, Enum):
    """Supported languages"""
    KINYARWANDA = "kinyarwanda"
    ENGLISH = "english"
    FRENCH = "french"


class BusinessCategoryEnum(str, Enum):
    """Business categories"""
    RESTAURANTS = "restaurants"
    HEALTHCARE = "healthcare"
    SHOPPING = "shopping"
    SERVICES = "services"
    ENTERTAINMENT = "entertainment"
    TRANSPORTATION = "transportation"
    EDUCATION = "education"
    TECHNOLOGY = "technology"
    AGRICULTURE = "agriculture"
    FINANCE = "finance"


class Location(BaseModel):
    """Geographic location model"""
    latitude: float = Field(..., ge=-90, le=90, description="Latitude coordinate")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude coordinate")
    province: Optional[str] = Field(None, description="Rwanda province")
    district: Optional[str] = Field(None, description="District name")
    sector: Optional[str] = Field(None, description="Sector name")
    address: Optional[str] = Field(None, description="Street address")


class SearchFilters(BaseModel):
    """Search filters for business discovery"""
    categories: Optional[List[BusinessCategoryEnum]] = Field(None, description="Business categories to include")
    min_rating: Optional[float] = Field(None, ge=0, le=5, description="Minimum rating (0-5)")
    max_distance_km: Optional[float] = Field(None, ge=0, description="Maximum distance in kilometers")
    price_range: Optional[str] = Field(None, regex="^[1-4]$", description="Price range (1=cheap, 4=expensive)")
    is_open_now: Optional[bool] = Field(None, description="Filter for currently open businesses")
    has_reviews: Optional[bool] = Field(None, description="Filter for businesses with reviews")
    is_verified: Optional[bool] = Field(None, description="Filter for verified businesses")


class UserPreferences(BaseModel):
    """User preferences for personalized results"""
    preferred_language: LanguageEnum = Field(LanguageEnum.KINYARWANDA, description="User's preferred language")
    preferred_categories: Optional[List[BusinessCategoryEnum]] = Field(None, description="Preferred business categories")
    default_radius_km: float = Field(5.0, ge=0.1, le=100, description="Default search radius")
    price_preference: Optional[str] = Field(None, regex="^[1-4]$", description="Price preference")


class SearchRequest(BaseModel):
    """Request model for intelligent search"""
    query: str = Field(..., min_length=1, max_length=500, description="Search query in natural language")
    location: Optional[Location] = Field(None, description="User's current location")
    filters: Optional[SearchFilters] = Field(None, description="Search filters")
    user_preferences: Optional[UserPreferences] = Field(None, description="User preferences")
    language: LanguageEnum = Field(LanguageEnum.KINYARWANDA, description="Query language")
    limit: int = Field(20, ge=1, le=100, description="Maximum number of results")
    
    @validator('query')
    def validate_query(cls, v):
        """Validate search query"""
        if not v.strip():
            raise ValueError('Query cannot be empty')
        return v.strip()


class BusinessResult(BaseModel):
    """Business search result model"""
    id: str = Field(..., description="Business unique identifier")
    name: str = Field(..., description="Business name")
    description: Optional[str] = Field(None, description="Business description")
    category: BusinessCategoryEnum = Field(..., description="Primary business category")
    location: Location = Field(..., description="Business location")
    rating: Optional[float] = Field(None, ge=0, le=5, description="Average rating")
    review_count: int = Field(0, ge=0, description="Number of reviews")
    price_range: Optional[str] = Field(None, description="Price range indicator")
    is_open_now: Optional[bool] = Field(None, description="Whether business is currently open")
    is_verified: bool = Field(False, description="Whether business is verified")
    distance_km: Optional[float] = Field(None, ge=0, description="Distance from user location")
    relevance_score: float = Field(..., ge=0, le=1, description="Search relevance score")
    contact_info: Optional[Dict[str, Any]] = Field(None, description="Contact information")
    opening_hours: Optional[Dict[str, Any]] = Field(None, description="Business hours")
    images: Optional[List[str]] = Field(None, description="Business image URLs")


class SearchResponse(BaseModel):
    """Response model for search results"""
    query: str = Field(..., description="Original search query")
    language: LanguageEnum = Field(..., description="Query language")
    total_results: int = Field(..., ge=0, description="Total number of results found")
    businesses: List[BusinessResult] = Field(..., description="List of business results")
    search_time_ms: float = Field(..., ge=0, description="Search processing time in milliseconds")
    location_used: Optional[Location] = Field(None, description="Location used for search")
    suggestions: Optional[List[str]] = Field(None, description="Search suggestions")
    intent: Optional[Dict[str, Any]] = Field(None, description="Detected user intent")
    entities: Optional[Dict[str, Any]] = Field(None, description="Extracted entities")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")


class ConversationContext(BaseModel):
    """Context for conversation continuity"""
    session_id: Optional[str] = Field(None, description="Conversation session ID")
    previous_messages: Optional[List[Dict[str, str]]] = Field(None, description="Previous conversation messages")
    user_intent: Optional[str] = Field(None, description="Detected user intent")
    entities: Optional[Dict[str, Any]] = Field(None, description="Extracted entities")
    search_context: Optional[Dict[str, Any]] = Field(None, description="Previous search context")


class ConversationRequest(BaseModel):
    """Request model for conversation AI"""
    message: str = Field(..., min_length=1, max_length=1000, description="User message")
    language: LanguageEnum = Field(LanguageEnum.KINYARWANDA, description="Message language")
    user_location: Optional[Location] = Field(None, description="User's current location")
    context: Optional[ConversationContext] = Field(None, description="Conversation context")
    
    @validator('message')
    def validate_message(cls, v):
        """Validate conversation message"""
        if not v.strip():
            raise ValueError('Message cannot be empty')
        return v.strip()


class ConversationAction(BaseModel):
    """Action that the AI suggests based on conversation"""
    action_type: str = Field(..., description="Type of action (search, navigate, call, etc.)")
    parameters: Dict[str, Any] = Field(..., description="Action parameters")
    confidence: float = Field(..., ge=0, le=1, description="Confidence in suggested action")


class ConversationResponse(BaseModel):
    """Response model for conversation AI"""
    message: str = Field(..., description="AI response message")
    language: LanguageEnum = Field(..., description="Response language")
    intent: Optional[str] = Field(None, description="Detected user intent")
    entities: Optional[Dict[str, Any]] = Field(None, description="Extracted entities")
    suggested_actions: Optional[List[ConversationAction]] = Field(None, description="Suggested actions")
    search_results: Optional[List[BusinessResult]] = Field(None, description="Related search results")
    requires_followup: bool = Field(False, description="Whether AI needs more information")
    confidence: float = Field(..., ge=0, le=1, description="Response confidence")
    processing_time_ms: float = Field(..., ge=0, description="Processing time in milliseconds")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")


class EntityType(str, Enum):
    """Types of entities that can be extracted"""
    BUSINESS_NAME = "business_name"
    BUSINESS_TYPE = "business_type"
    LOCATION = "location"
    PRICE = "price"
    TIME = "time"
    RATING = "rating"
    PERSON = "person"
    PRODUCT = "product"


class ExtractedEntity(BaseModel):
    """Extracted entity from text"""
    text: str = Field(..., description="Original text of the entity")
    entity_type: EntityType = Field(..., description="Type of entity")
    confidence: float = Field(..., ge=0, le=1, description="Extraction confidence")
    start_pos: int = Field(..., ge=0, description="Start position in text")
    end_pos: int = Field(..., ge=0, description="End position in text")
    normalized_value: Optional[str] = Field(None, description="Normalized entity value")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional entity metadata")


class IntentClassification(BaseModel):
    """User intent classification result"""
    intent: str = Field(..., description="Classified intent")
    confidence: float = Field(..., ge=0, le=1, description="Classification confidence")
    sub_intents: Optional[List[str]] = Field(None, description="Sub-intents or intent hierarchy")
    entities: Optional[List[ExtractedEntity]] = Field(None, description="Entities related to intent")


class ModelStatus(BaseModel):
    """AI model status information"""
    model_name: str = Field(..., description="Name of the model")
    model_type: str = Field(..., description="Type of model (transformer, embedding, etc.)")
    is_loaded: bool = Field(..., description="Whether model is loaded")
    memory_usage_mb: Optional[float] = Field(None, description="Memory usage in MB")
    last_used: Optional[datetime] = Field(None, description="Last time model was used")
    load_time_ms: Optional[float] = Field(None, description="Time taken to load model")
    version: Optional[str] = Field(None, description="Model version")


class HealthStatus(BaseModel):
    """System health status"""
    status: str = Field(..., description="Overall status (healthy, degraded, unhealthy)")
    version: str = Field(..., description="Service version")
    uptime_seconds: float = Field(..., description="Service uptime in seconds")
    models_loaded: int = Field(..., description="Number of loaded models")
    memory_usage_mb: float = Field(..., description="Total memory usage in MB")
    active_requests: int = Field(..., description="Number of active requests")
    total_requests: int = Field(..., description="Total requests processed")
    error_rate: float = Field(..., description="Error rate percentage")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Status timestamp")


class RecommendationItem(BaseModel):
    """Recommendation result item"""
    business: BusinessResult = Field(..., description="Recommended business")
    score: float = Field(..., ge=0, le=1, description="Recommendation score")
    reason: str = Field(..., description="Reason for recommendation")
    recommendation_type: str = Field(..., description="Type of recommendation (collaborative, content, hybrid)")


class AnalyticsEvent(BaseModel):
    """Analytics event for tracking"""
    event_type: str = Field(..., description="Type of analytics event")
    user_id: Optional[str] = Field(None, description="User identifier")
    session_id: Optional[str] = Field(None, description="Session identifier")
    data: Dict[str, Any] = Field(..., description="Event data")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Event timestamp")
    ip_address: Optional[str] = Field(None, description="User IP address")
    user_agent: Optional[str] = Field(None, description="User agent string")
