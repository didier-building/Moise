"""
BusiMap Rwanda - Intelligent Search Engine
Advanced AI-powered search with multilingual support and semantic understanding
"""

import asyncio
import logging
import time
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
import redis
import json
import re
from geopy.distance import geodesic
from fuzzywuzzy import fuzz

from core.config import get_settings, BUSINESS_KEYWORDS, RWANDA_LOCATION_DATA
from core.models import (
    SearchRequest, SearchResponse, BusinessResult, Location,
    ExtractedEntity, EntityType, IntentClassification
)
from services.model_manager import ModelManager

logger = logging.getLogger(__name__)


class SearchEngine:
    """
    Advanced AI-powered search engine with semantic understanding
    """
    
    def __init__(self, model_manager: ModelManager):
        self.model_manager = model_manager
        self.settings = get_settings()
        self.redis_client = None
        self.tfidf_vectorizer = None
        self.business_embeddings = {}
        self.location_cache = {}
    
    async def initialize(self):
        """Initialize search engine components"""
        logger.info("🔍 Initializing Search Engine...")
        
        try:
            # Initialize Redis connection
            self.redis_client = redis.Redis(
                host=self.settings.redis_host,
                port=self.settings.redis_port,
                password=self.settings.redis_password,
                db=self.settings.redis_db,
                decode_responses=True
            )
            
            # Initialize TF-IDF vectorizer for text similarity
            self.tfidf_vectorizer = TfidfVectorizer(
                max_features=5000,
                stop_words='english',
                ngram_range=(1, 3)
            )
            
            # Preload business data and create embeddings
            await self._preload_business_data()
            
            logger.info("✅ Search Engine initialized successfully!")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Search Engine: {str(e)}")
            raise
    
    async def search(
        self,
        query: str,
        location: Optional[Location] = None,
        filters: Optional[Dict] = None,
        user_preferences: Optional[Dict] = None,
        limit: int = 20
    ) -> SearchResponse:
        """
        Perform intelligent search with AI-powered understanding
        """
        start_time = time.time()
        
        try:
            logger.info(f"🔍 Processing search: '{query[:50]}...'")
            
            # Step 1: Analyze user intent and extract entities
            intent_analysis = await self.analyze_intent(query)
            entities = await self.extract_entities(query)
            
            # Step 2: Expand and process query
            processed_query = await self._process_query(query, intent_analysis, entities)
            
            # Step 3: Get semantic embeddings
            query_embedding = await self._get_query_embedding(processed_query)
            
            # Step 4: Search businesses using multiple approaches
            businesses = await self._search_businesses(
                query=processed_query,
                query_embedding=query_embedding,
                location=location,
                filters=filters,
                intent_analysis=intent_analysis,
                entities=entities,
                limit=limit
            )
            
            # Step 5: Rank and filter results
            ranked_businesses = await self._rank_results(
                businesses=businesses,
                query=query,
                location=location,
                user_preferences=user_preferences,
                intent_analysis=intent_analysis
            )
            
            # Step 6: Generate suggestions
            suggestions = await self._generate_suggestions(query, intent_analysis, entities)
            
            search_time = (time.time() - start_time) * 1000
            
            response = SearchResponse(
                query=query,
                language=self._detect_language(query),
                total_results=len(ranked_businesses),
                businesses=ranked_businesses[:limit],
                search_time_ms=search_time,
                location_used=location,
                suggestions=suggestions,
                intent=intent_analysis,
                entities=entities
            )
            
            # Cache results for performance
            await self._cache_search_results(query, response)
            
            logger.info(f"✅ Search completed in {search_time:.2f}ms, found {len(ranked_businesses)} results")
            return response
            
        except Exception as e:
            logger.error(f"❌ Search failed: {str(e)}")
            raise
    
    async def analyze_intent(self, text: str, language: str = "kinyarwanda") -> Dict[str, Any]:
        """
        Analyze user intent from search text
        """
        try:
            # Get AI models
            text_classifier = self.model_manager.get_model('text_classifier')
            
            # Clean and prepare text
            cleaned_text = self._clean_text(text)
            
            # Classify intent using AI model
            classification_result = text_classifier(cleaned_text)
            
            # Enhanced intent detection using patterns
            intent_patterns = self._detect_intent_patterns(text.lower())
            
            # Combine AI classification with pattern matching
            primary_intent = self._determine_primary_intent(classification_result, intent_patterns)
            
            return {
                "primary_intent": primary_intent,
                "confidence": classification_result[0]['score'] if classification_result else 0.5,
                "detected_patterns": intent_patterns,
                "ai_classification": classification_result,
                "language": language
            }
            
        except Exception as e:
            logger.error(f"Intent analysis failed: {str(e)}")
            return {
                "primary_intent": "search_business",
                "confidence": 0.5,
                "detected_patterns": [],
                "language": language
            }
    
    async def extract_entities(self, text: str, language: str = "kinyarwanda") -> Dict[str, List[ExtractedEntity]]:
        """
        Extract business-related entities from text
        """
        try:
            # Get NLP models
            ner_pipeline = self.model_manager.get_model('ner_pipeline')
            spacy_nlp = self.model_manager.get_model('spacy_nlp')
            
            entities = {
                "business_types": [],
                "locations": [],
                "products": [],
                "prices": [],
                "times": [],
                "ratings": []
            }
            
            # Use Hugging Face NER pipeline
            ner_results = ner_pipeline(text)
            
            for entity in ner_results:
                extracted_entity = ExtractedEntity(
                    text=entity['word'],
                    entity_type=self._map_entity_type(entity['entity_group']),
                    confidence=entity['score'],
                    start_pos=entity['start'],
                    end_pos=entity['end'],
                    normalized_value=entity['word']
                )
                
                # Categorize entity
                category = self._categorize_entity(extracted_entity.text, language)
                if category in entities:
                    entities[category].append(extracted_entity)
            
            # Use spaCy for additional entity extraction
            doc = spacy_nlp(text)
            for ent in doc.ents:
                if ent.label_ in ['ORG', 'GPE', 'PRODUCT', 'MONEY', 'TIME']:
                    extracted_entity = ExtractedEntity(
                        text=ent.text,
                        entity_type=self._map_spacy_entity_type(ent.label_),
                        confidence=0.8,  # spaCy doesn't provide confidence scores
                        start_pos=ent.start_char,
                        end_pos=ent.end_char,
                        normalized_value=ent.text.lower()
                    )
                    
                    category = self._categorize_entity(extracted_entity.text, language)
                    if category in entities:
                        entities[category].append(extracted_entity)
            
            # Extract Rwanda-specific locations
            location_entities = self._extract_rwanda_locations(text)
            entities["locations"].extend(location_entities)
            
            # Extract business keywords specific to Rwanda
            business_entities = self._extract_business_keywords(text, language)
            entities["business_types"].extend(business_entities)
            
            return entities
            
        except Exception as e:
            logger.error(f"Entity extraction failed: {str(e)}")
            return {}
    
    async def _search_businesses(
        self,
        query: str,
        query_embedding: np.ndarray,
        location: Optional[Location],
        filters: Optional[Dict],
        intent_analysis: Dict,
        entities: Dict,
        limit: int
    ) -> List[BusinessResult]:
        """
        Search businesses using multiple approaches and combine results
        """
        try:
            # Approach 1: Semantic search using embeddings
            semantic_results = await self._semantic_search(query_embedding, limit * 2)
            
            # Approach 2: Keyword-based search
            keyword_results = await self._keyword_search(query, entities, limit * 2)
            
            # Approach 3: Location-based search
            location_results = []
            if location:
                location_results = await self._location_search(location, filters, limit * 2)
            
            # Approach 4: Category-based search
            category_results = await self._category_search(entities, limit * 2)
            
            # Combine and deduplicate results
            combined_results = self._combine_search_results([
                semantic_results,
                keyword_results,
                location_results,
                category_results
            ])
            
            # Apply filters
            filtered_results = self._apply_filters(combined_results, filters)
            
            return filtered_results
            
        except Exception as e:
            logger.error(f"Business search failed: {str(e)}")
            return []
    
    async def _semantic_search(self, query_embedding: np.ndarray, limit: int) -> List[BusinessResult]:
        """
        Perform semantic search using sentence embeddings
        """
        try:
            # Get cached business embeddings
            business_embeddings = await self._get_business_embeddings()
            
            if not business_embeddings:
                return []
            
            # Calculate similarity scores
            similarities = {}
            for business_id, embedding in business_embeddings.items():
                similarity = cosine_similarity([query_embedding], [embedding])[0][0]
                similarities[business_id] = similarity
            
            # Sort by similarity and get top results
            sorted_businesses = sorted(similarities.items(), key=lambda x: x[1], reverse=True)
            top_business_ids = [bid for bid, score in sorted_businesses[:limit]]
            
            # Fetch business details
            businesses = await self._fetch_business_details(top_business_ids)
            
            # Add relevance scores
            for business in businesses:
                business.relevance_score = similarities.get(business.id, 0.0)
            
            return businesses
            
        except Exception as e:
            logger.error(f"Semantic search failed: {str(e)}")
            return []
    
    async def _keyword_search(self, query: str, entities: Dict, limit: int) -> List[BusinessResult]:
        """
        Perform keyword-based search
        """
        try:
            # Extract relevant keywords from query and entities
            keywords = self._extract_search_keywords(query, entities)
            
            # Search businesses by keywords
            business_ids = await self._search_by_keywords(keywords)
            
            # Fetch business details
            businesses = await self._fetch_business_details(business_ids[:limit])
            
            # Calculate keyword relevance scores
            for business in businesses:
                business.relevance_score = self._calculate_keyword_relevance(business, keywords)
            
            return businesses
            
        except Exception as e:
            logger.error(f"Keyword search failed: {str(e)}")
            return []
    
    async def _location_search(self, location: Location, filters: Optional[Dict], limit: int) -> List[BusinessResult]:
        """
        Perform location-based search
        """
        try:
            # Get businesses within radius
            radius_km = filters.get('max_distance_km', self.settings.default_search_radius_km) if filters else self.settings.default_search_radius_km
            
            nearby_businesses = await self._get_businesses_near_location(
                location.latitude,
                location.longitude,
                radius_km,
                limit
            )
            
            # Calculate distances and add to results
            for business in nearby_businesses:
                business.distance_km = geodesic(
                    (location.latitude, location.longitude),
                    (business.location.latitude, business.location.longitude)
                ).kilometers
                
                # Location relevance decreases with distance
                business.relevance_score = max(0, 1 - (business.distance_km / radius_km))
            
            return nearby_businesses
            
        except Exception as e:
            logger.error(f"Location search failed: {str(e)}")
            return []
    
    async def _category_search(self, entities: Dict, limit: int) -> List[BusinessResult]:
        """
        Search businesses by category based on extracted entities
        """
        try:
            business_types = entities.get('business_types', [])
            if not business_types:
                return []
            
            # Get businesses matching the detected categories
            category_businesses = []
            for entity in business_types:
                businesses = await self._get_businesses_by_category(entity.normalized_value, limit)
                category_businesses.extend(businesses)
            
            # Remove duplicates
            unique_businesses = self._deduplicate_businesses(category_businesses)
            
            # Set relevance scores based on entity confidence
            for business in unique_businesses:
                max_confidence = max([e.confidence for e in business_types], default=0.5)
                business.relevance_score = max_confidence
            
            return unique_businesses[:limit]
            
        except Exception as e:
            logger.error(f"Category search failed: {str(e)}")
            return []
    
    async def _get_query_embedding(self, query: str) -> np.ndarray:
        """
        Get semantic embedding for search query
        """
        try:
            sentence_transformer = self.model_manager.get_model('sentence_transformer')
            embedding = sentence_transformer.encode(query)
            return embedding
        except Exception as e:
            logger.error(f"Failed to get query embedding: {str(e)}")
            return np.zeros(384)  # Default embedding size
    
    def _detect_language(self, text: str) -> str:
        """
        Detect language of the input text
        """
        try:
            from langdetect import detect
            detected = detect(text)
            
            # Map language codes to our supported languages
            language_mapping = {
                'en': 'english',
                'fr': 'french',
                'rw': 'kinyarwanda'
            }
            
            return language_mapping.get(detected, 'kinyarwanda')
        except:
            return 'kinyarwanda'  # Default to Kinyarwanda
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text for processing"""
        # Remove special characters but keep accented characters for Kinyarwanda
        text = re.sub(r'[^\w\s\u00C0-\u017F]', ' ', text)
        # Normalize whitespace
        text = ' '.join(text.split())
        return text.lower()
    
    # Additional helper methods would continue here...
    # Due to length constraints, I'm showing the core structure
    
    async def _preload_business_data(self):
        """Preload and cache business data for faster searches"""
        # Implementation for preloading business data
        pass
    
    async def _cache_search_results(self, query: str, response: SearchResponse):
        """Cache search results for performance"""
        # Implementation for caching
        pass
    
    # ... Additional helper methods for the search engine
    
    def _extract_rwanda_locations(self, text: str) -> List[ExtractedEntity]:
        """Extract Rwanda-specific location entities"""
        entities = []
        text_lower = text.lower()
        
        # Check for provinces, districts, and sectors
        for province_key, province_data in RWANDA_LOCATION_DATA['provinces'].items():
            province_name = province_data['name'].lower()
            if province_name in text_lower:
                entities.append(ExtractedEntity(
                    text=province_data['name'],
                    entity_type=EntityType.LOCATION,
                    confidence=0.9,
                    start_pos=text_lower.find(province_name),
                    end_pos=text_lower.find(province_name) + len(province_name),
                    normalized_value=province_key
                ))
            
            # Check districts within province
            for district in province_data.get('districts', []):
                if district.lower() in text_lower:
                    entities.append(ExtractedEntity(
                        text=district,
                        entity_type=EntityType.LOCATION,
                        confidence=0.8,
                        start_pos=text_lower.find(district.lower()),
                        end_pos=text_lower.find(district.lower()) + len(district),
                        normalized_value=district.lower()
                    ))
        
        return entities
    
    def _extract_business_keywords(self, text: str, language: str) -> List[ExtractedEntity]:
        """Extract business-related keywords"""
        entities = []
        text_lower = text.lower()
        
        if language in BUSINESS_KEYWORDS:
            for category, keywords in BUSINESS_KEYWORDS[language].items():
                for keyword in keywords:
                    if keyword.lower() in text_lower:
                        entities.append(ExtractedEntity(
                            text=keyword,
                            entity_type=EntityType.BUSINESS_TYPE,
                            confidence=0.8,
                            start_pos=text_lower.find(keyword.lower()),
                            end_pos=text_lower.find(keyword.lower()) + len(keyword),
                            normalized_value=category
                        ))
        
        return entities
