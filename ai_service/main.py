"""
BusiMap Rwanda - AI Service Main Application
Professional FastAPI service for intelligent business search
"""

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import time
from typing import Optional, List, Dict, Any

from core.config import get_settings
from core.models import SearchRequest, SearchResponse, ConversationRequest, ConversationResponse
from services.search_engine import SearchEngine
from services.conversation_ai import ConversationAI
from services.recommendation_engine import RecommendationEngine
from services.model_manager import ModelManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global services
search_engine: Optional[SearchEngine] = None
conversation_ai: Optional[ConversationAI] = None
recommendation_engine: Optional[RecommendationEngine] = None
model_manager: Optional[ModelManager] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events"""
    # Startup
    logger.info("🤖 Initializing BusiMap Rwanda AI Service...")
    
    global search_engine, conversation_ai, recommendation_engine, model_manager
    
    try:
        # Initialize model manager first
        model_manager = ModelManager()
        await model_manager.initialize()
        
        # Initialize core services
        search_engine = SearchEngine(model_manager)
        conversation_ai = ConversationAI(model_manager)
        recommendation_engine = RecommendationEngine(model_manager)
        
        # Load and cache models
        await search_engine.initialize()
        await conversation_ai.initialize()
        await recommendation_engine.initialize()
        
        logger.info("✅ AI Service initialized successfully!")
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize AI Service: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("🔄 Shutting down AI Service...")
    if model_manager:
        await model_manager.cleanup()


# Create FastAPI application
app = FastAPI(
    title="BusiMap Rwanda AI Service",
    description="Intelligent search and conversation AI for Rwanda's business discovery platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Get settings
settings = get_settings()


@app.middleware("http")
async def add_process_time_header(request, call_next):
    """Add processing time to response headers"""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


@app.get("/health/")
async def health_check():
    """Health check endpoint for monitoring"""
    try:
        # Check if services are initialized
        if not all([search_engine, conversation_ai, recommendation_engine, model_manager]):
            return JSONResponse(
                status_code=503,
                content={
                    "status": "unhealthy",
                    "message": "Services not fully initialized",
                    "timestamp": time.time()
                }
            )
        
        # Check model status
        model_status = await model_manager.check_health()
        
        return {
            "status": "healthy",
            "version": "1.0.0",
            "models_loaded": model_status["models_loaded"],
            "memory_usage": model_status["memory_usage"],
            "timestamp": time.time(),
            "services": {
                "search_engine": "ready",
                "conversation_ai": "ready",
                "recommendation_engine": "ready",
                "model_manager": "ready"
            }
        }
    
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "error": str(e),
                "timestamp": time.time()
            }
        )


@app.post("/search/", response_model=SearchResponse)
async def intelligent_search(
    request: SearchRequest,
    background_tasks: BackgroundTasks
):
    """
    Intelligent business search with AI-powered understanding
    """
    try:
        if not search_engine:
            raise HTTPException(status_code=503, detail="Search engine not initialized")
        
        logger.info(f"Search request: {request.query[:100]}...")
        
        # Perform intelligent search
        results = await search_engine.search(
            query=request.query,
            location=request.location,
            filters=request.filters,
            user_preferences=request.user_preferences,
            limit=request.limit
        )
        
        # Log search for analytics (background task)
        background_tasks.add_task(
            log_search_analytics,
            request.query,
            request.location,
            len(results.businesses)
        )
        
        return results
    
    except Exception as e:
        logger.error(f"Search error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@app.post("/conversation/", response_model=ConversationResponse)
async def conversation_chat(
    request: ConversationRequest,
    background_tasks: BackgroundTasks
):
    """
    Conversational AI for natural business discovery
    """
    try:
        if not conversation_ai:
            raise HTTPException(status_code=503, detail="Conversation AI not initialized")
        
        logger.info(f"Conversation: {request.message[:100]}...")
        
        # Process conversation
        response = await conversation_ai.process_message(
            message=request.message,
            language=request.language,
            context=request.context,
            user_location=request.user_location
        )
        
        # Log conversation for improvement (background task)
        background_tasks.add_task(
            log_conversation_analytics,
            request.message,
            response.message,
            request.language
        )
        
        return response
    
    except Exception as e:
        logger.error(f"Conversation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Conversation failed: {str(e)}")


@app.post("/recommendations/")
async def get_recommendations(
    user_id: str,
    location: Optional[Dict[str, float]] = None,
    limit: int = 10,
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """
    Get personalized business recommendations
    """
    try:
        if not recommendation_engine:
            raise HTTPException(status_code=503, detail="Recommendation engine not initialized")
        
        logger.info(f"Recommendations request for user: {user_id}")
        
        # Get recommendations
        recommendations = await recommendation_engine.get_recommendations(
            user_id=user_id,
            location=location,
            limit=limit
        )
        
        # Log recommendation request (background task)
        background_tasks.add_task(
            log_recommendation_analytics,
            user_id,
            len(recommendations)
        )
        
        return {
            "recommendations": recommendations,
            "total_count": len(recommendations),
            "user_id": user_id,
            "timestamp": time.time()
        }
    
    except Exception as e:
        logger.error(f"Recommendation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Recommendations failed: {str(e)}")


@app.post("/analyze/intent/")
async def analyze_intent(
    text: str,
    language: str = "kinyarwanda"
):
    """
    Analyze user intent from text
    """
    try:
        if not conversation_ai:
            raise HTTPException(status_code=503, detail="Conversation AI not initialized")
        
        intent_analysis = await conversation_ai.analyze_intent(text, language)
        
        return {
            "text": text,
            "language": language,
            "intent": intent_analysis,
            "timestamp": time.time()
        }
    
    except Exception as e:
        logger.error(f"Intent analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Intent analysis failed: {str(e)}")


@app.post("/extract/entities/")
async def extract_entities(
    text: str,
    language: str = "kinyarwanda"
):
    """
    Extract business-related entities from text
    """
    try:
        if not search_engine:
            raise HTTPException(status_code=503, detail="Search engine not initialized")
        
        entities = await search_engine.extract_entities(text, language)
        
        return {
            "text": text,
            "language": language,
            "entities": entities,
            "timestamp": time.time()
        }
    
    except Exception as e:
        logger.error(f"Entity extraction error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Entity extraction failed: {str(e)}")


@app.get("/models/status/")
async def get_model_status():
    """
    Get status of loaded AI models
    """
    try:
        if not model_manager:
            raise HTTPException(status_code=503, detail="Model manager not initialized")
        
        status = await model_manager.get_detailed_status()
        return status
    
    except Exception as e:
        logger.error(f"Model status error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Model status failed: {str(e)}")


@app.post("/models/reload/")
async def reload_models():
    """
    Reload AI models (admin only)
    """
    try:
        if not model_manager:
            raise HTTPException(status_code=503, detail="Model manager not initialized")
        
        await model_manager.reload_models()
        
        return {
            "message": "Models reloaded successfully",
            "timestamp": time.time()
        }
    
    except Exception as e:
        logger.error(f"Model reload error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Model reload failed: {str(e)}")


# Background task functions
async def log_search_analytics(query: str, location: Optional[Dict], result_count: int):
    """Log search analytics for improvement"""
    try:
        # Implement analytics logging
        logger.info(f"Search analytics: query='{query[:50]}...', results={result_count}")
    except Exception as e:
        logger.error(f"Search analytics logging failed: {str(e)}")


async def log_conversation_analytics(message: str, response: str, language: str):
    """Log conversation analytics for improvement"""
    try:
        # Implement conversation analytics logging
        logger.info(f"Conversation analytics: lang={language}, message='{message[:50]}...'")
    except Exception as e:
        logger.error(f"Conversation analytics logging failed: {str(e)}")


async def log_recommendation_analytics(user_id: str, recommendation_count: int):
    """Log recommendation analytics"""
    try:
        # Implement recommendation analytics logging
        logger.info(f"Recommendation analytics: user={user_id}, count={recommendation_count}")
    except Exception as e:
        logger.error(f"Recommendation analytics logging failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )
