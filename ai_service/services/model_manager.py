"""
BusiMap Rwanda - AI Model Manager
Professional management of AI models with caching and optimization
"""

import asyncio
import logging
import psutil
import time
from typing import Dict, Any, Optional, List
from pathlib import Path
import torch
from transformers import (
    AutoTokenizer, AutoModel, AutoModelForSequenceClassification,
    pipeline
)
from sentence_transformers import SentenceTransformer
import spacy
import nltk
from core.config import get_settings
from core.models import ModelStatus, HealthStatus

logger = logging.getLogger(__name__)


class ModelManager:
    """
    Centralized AI model management with intelligent caching
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.models: Dict[str, Any] = {}
        self.tokenizers: Dict[str, Any] = {}
        self.model_stats: Dict[str, Dict] = {}
        self.initialization_time = time.time()
        
        # Ensure model directories exist
        Path(self.settings.model_cache_dir).mkdir(parents=True, exist_ok=True)
        Path(self.settings.huggingface_cache_dir).mkdir(parents=True, exist_ok=True)
    
    async def initialize(self):
        """Initialize all required AI models"""
        logger.info("🔄 Initializing AI models...")
        
        try:
            # Load models in parallel for faster startup
            await asyncio.gather(
                self._load_sentence_transformer(),
                self._load_language_model(),
                self._load_classification_model(),
                self._load_spacy_models(),
                self._load_nltk_data(),
                self._create_pipelines()
            )
            
            logger.info("✅ All AI models initialized successfully!")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize AI models: {str(e)}")
            raise
    
    async def _load_sentence_transformer(self):
        """Load sentence transformer for semantic search"""
        try:
            logger.info("Loading sentence transformer model...")
            start_time = time.time()
            
            model = SentenceTransformer(
                self.settings.sentence_transformer_model,
                cache_folder=self.settings.huggingface_cache_dir
            )
            
            load_time = (time.time() - start_time) * 1000
            
            self.models['sentence_transformer'] = model
            self.model_stats['sentence_transformer'] = {
                'load_time_ms': load_time,
                'memory_usage_mb': self._get_model_memory_usage(),
                'last_used': time.time()
            }
            
            logger.info(f"✅ Sentence transformer loaded in {load_time:.2f}ms")
            
        except Exception as e:
            logger.error(f"Failed to load sentence transformer: {str(e)}")
            raise
    
    async def _load_language_model(self):
        """Load multilingual language model"""
        try:
            logger.info("Loading language model...")
            start_time = time.time()
            
            tokenizer = AutoTokenizer.from_pretrained(
                self.settings.language_model,
                cache_dir=self.settings.huggingface_cache_dir
            )
            model = AutoModel.from_pretrained(
                self.settings.language_model,
                cache_dir=self.settings.huggingface_cache_dir
            )
            
            load_time = (time.time() - start_time) * 1000
            
            self.tokenizers['language_model'] = tokenizer
            self.models['language_model'] = model
            self.model_stats['language_model'] = {
                'load_time_ms': load_time,
                'memory_usage_mb': self._get_model_memory_usage(),
                'last_used': time.time()
            }
            
            logger.info(f"✅ Language model loaded in {load_time:.2f}ms")
            
        except Exception as e:
            logger.error(f"Failed to load language model: {str(e)}")
            raise
    
    async def _load_classification_model(self):
        """Load text classification model"""
        try:
            logger.info("Loading classification model...")
            start_time = time.time()
            
            tokenizer = AutoTokenizer.from_pretrained(
                self.settings.classification_model,
                cache_dir=self.settings.huggingface_cache_dir
            )
            model = AutoModelForSequenceClassification.from_pretrained(
                self.settings.classification_model,
                cache_dir=self.settings.huggingface_cache_dir
            )
            
            load_time = (time.time() - start_time) * 1000
            
            self.tokenizers['classification_model'] = tokenizer
            self.models['classification_model'] = model
            self.model_stats['classification_model'] = {
                'load_time_ms': load_time,
                'memory_usage_mb': self._get_model_memory_usage(),
                'last_used': time.time()
            }
            
            logger.info(f"✅ Classification model loaded in {load_time:.2f}ms")
            
        except Exception as e:
            logger.error(f"Failed to load classification model: {str(e)}")
            raise
    
    async def _load_spacy_models(self):
        """Load spaCy models for NLP tasks"""
        try:
            logger.info("Loading spaCy models...")
            start_time = time.time()
            
            # Load English model (best available for multilingual tasks)
            nlp = spacy.load("en_core_web_sm")
            
            load_time = (time.time() - start_time) * 1000
            
            self.models['spacy_nlp'] = nlp
            self.model_stats['spacy_nlp'] = {
                'load_time_ms': load_time,
                'memory_usage_mb': self._get_model_memory_usage(),
                'last_used': time.time()
            }
            
            logger.info(f"✅ spaCy models loaded in {load_time:.2f}ms")
            
        except Exception as e:
            logger.error(f"Failed to load spaCy models: {str(e)}")
            raise
    
    async def _load_nltk_data(self):
        """Load NLTK data"""
        try:
            logger.info("Loading NLTK data...")
            start_time = time.time()
            
            # Download required NLTK data
            nltk.download('punkt', quiet=True)
            nltk.download('stopwords', quiet=True)
            nltk.download('wordnet', quiet=True)
            nltk.download('averaged_perceptron_tagger', quiet=True)
            
            load_time = (time.time() - start_time) * 1000
            
            self.model_stats['nltk_data'] = {
                'load_time_ms': load_time,
                'memory_usage_mb': 0,  # NLTK data doesn't use significant memory
                'last_used': time.time()
            }
            
            logger.info(f"✅ NLTK data loaded in {load_time:.2f}ms")
            
        except Exception as e:
            logger.error(f"Failed to load NLTK data: {str(e)}")
            raise
    
    async def _create_pipelines(self):
        """Create Hugging Face pipelines for common tasks"""
        try:
            logger.info("Creating AI pipelines...")
            start_time = time.time()
            
            # Text classification pipeline
            text_classifier = pipeline(
                "text-classification",
                model=self.settings.classification_model,
                tokenizer=self.settings.classification_model,
                framework="pt"
            )
            
            # Named Entity Recognition pipeline
            ner_pipeline = pipeline(
                "ner",
                model=self.settings.language_model,
                tokenizer=self.settings.language_model,
                framework="pt",
                aggregation_strategy="simple"
            )
            
            load_time = (time.time() - start_time) * 1000
            
            self.models['text_classifier'] = text_classifier
            self.models['ner_pipeline'] = ner_pipeline
            self.model_stats['pipelines'] = {
                'load_time_ms': load_time,
                'memory_usage_mb': self._get_model_memory_usage(),
                'last_used': time.time()
            }
            
            logger.info(f"✅ AI pipelines created in {load_time:.2f}ms")
            
        except Exception as e:
            logger.error(f"Failed to create AI pipelines: {str(e)}")
            raise
    
    def get_model(self, model_name: str) -> Any:
        """Get loaded model by name"""
        if model_name not in self.models:
            raise ValueError(f"Model '{model_name}' not loaded")
        
        # Update last used timestamp
        if model_name in self.model_stats:
            self.model_stats[model_name]['last_used'] = time.time()
        
        return self.models[model_name]
    
    def get_tokenizer(self, tokenizer_name: str) -> Any:
        """Get loaded tokenizer by name"""
        if tokenizer_name not in self.tokenizers:
            raise ValueError(f"Tokenizer '{tokenizer_name}' not loaded")
        
        return self.tokenizers[tokenizer_name]
    
    async def check_health(self) -> Dict[str, Any]:
        """Check health status of AI models"""
        try:
            memory_info = psutil.virtual_memory()
            process = psutil.Process()
            
            return {
                "status": "healthy",
                "models_loaded": len(self.models),
                "memory_usage": {
                    "total_mb": memory_info.total / 1024 / 1024,
                    "available_mb": memory_info.available / 1024 / 1024,
                    "process_mb": process.memory_info().rss / 1024 / 1024,
                    "percent": memory_info.percent
                },
                "uptime_seconds": time.time() - self.initialization_time,
                "torch_cuda_available": torch.cuda.is_available(),
                "torch_cuda_devices": torch.cuda.device_count() if torch.cuda.is_available() else 0
            }
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return {
                "status": "unhealthy",
                "error": str(e),
                "models_loaded": len(self.models)
            }
    
    async def get_detailed_status(self) -> Dict[str, Any]:
        """Get detailed status of all models"""
        model_statuses = []
        
        for model_name, stats in self.model_stats.items():
            model_status = ModelStatus(
                model_name=model_name,
                model_type=self._get_model_type(model_name),
                is_loaded=model_name in self.models,
                memory_usage_mb=stats.get('memory_usage_mb'),
                last_used=stats.get('last_used'),
                load_time_ms=stats.get('load_time_ms'),
                version="1.0.0"
            )
            model_statuses.append(model_status.dict())
        
        health_info = await self.check_health()
        
        return {
            "overall_status": health_info["status"],
            "models": model_statuses,
            "system_info": health_info,
            "uptime_seconds": time.time() - self.initialization_time
        }
    
    async def reload_models(self):
        """Reload all AI models"""
        logger.info("🔄 Reloading AI models...")
        
        # Clear existing models
        self.models.clear()
        self.tokenizers.clear()
        self.model_stats.clear()
        
        # Reinitialize
        await self.initialize()
        
        logger.info("✅ AI models reloaded successfully!")
    
    async def cleanup(self):
        """Cleanup resources on shutdown"""
        logger.info("🧹 Cleaning up AI models...")
        
        # Clear models from memory
        self.models.clear()
        self.tokenizers.clear()
        self.model_stats.clear()
        
        # Force garbage collection
        import gc
        gc.collect()
        
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        logger.info("✅ AI models cleanup completed")
    
    def _get_model_memory_usage(self) -> float:
        """Get current memory usage in MB"""
        try:
            process = psutil.Process()
            return process.memory_info().rss / 1024 / 1024
        except:
            return 0.0
    
    def _get_model_type(self, model_name: str) -> str:
        """Get model type based on name"""
        type_mapping = {
            'sentence_transformer': 'embedding',
            'language_model': 'transformer',
            'classification_model': 'classifier',
            'spacy_nlp': 'nlp_pipeline',
            'nltk_data': 'nlp_data',
            'text_classifier': 'pipeline',
            'ner_pipeline': 'pipeline'
        }
        return type_mapping.get(model_name, 'unknown')
