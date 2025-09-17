"""
BusiMap Rwanda - Data Preprocessing
Advanced data preprocessing for AI training
"""

import re
import json
import logging
from typing import List, Dict, Any, Tuple, Optional
from datetime import datetime

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.feature_extraction.text import TfidfVectorizer


class DataPreprocessor:
    """
    Advanced data preprocessing for Rwanda business intelligence
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Rwanda-specific preprocessing rules
        self.kinyarwanda_stop_words = [
            'na', 'ni', 'mu', 'ku', 'kw', 'by', 'cy', 'ry', 'nk', 'ngo', 'ko'
        ]
        
        self.french_stop_words = [
            'le', 'la', 'les', 'un', 'une', 'des', 'de', 'du', 'et', 'à', 'dans'
        ]
        
        # Business-specific keywords mapping
        self.business_keywords_mapping = {
            'restaurant': ['restaurant', 'resitora', 'resto', 'dining', 'food'],
            'hotel': ['hotel', 'hoteli', 'accommodation', 'lodging'],
            'pharmacy': ['pharmacy', 'farumasi', 'pharmacie', 'medicine'],
            'hospital': ['hospital', 'hospitali', 'hôpital', 'clinic', 'medical']
        }
        
        # Location standardization
        self.location_mapping = {
            'kigali': ['kigali', 'kgl', 'capital'],
            'musanze': ['musanze', 'ruhengeri'],
            'huye': ['huye', 'butare'],
            'rubavu': ['rubavu', 'gisenyi'],
            'nyanza': ['nyanza', 'nyabisindu']
        }
    
    def preprocess_text(self, text: str, language: str = 'auto') -> str:
        """
        Comprehensive text preprocessing for multilingual content
        """
        if not text:
            return ""
        
        # Detect language if auto
        if language == 'auto':
            language = self._detect_language(text)
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\.,!?-]', ' ', text)
        
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Language-specific preprocessing
        if language == 'kinyarwanda':
            text = self._preprocess_kinyarwanda(text)
        elif language == 'french':
            text = self._preprocess_french(text)
        else:  # English
            text = self._preprocess_english(text)
        
        # Business-specific normalization
        text = self._normalize_business_terms(text)
        
        # Location normalization
        text = self._normalize_locations(text)
        
        return text
    
    def _detect_language(self, text: str) -> str:
        """Simple language detection"""
        text_lower = text.lower()
        
        # Check for Kinyarwanda indicators
        kinyarwanda_indicators = ['nza', 'cyane', 'hafi', 'aha', 'mu', 'ku', 'kw']
        if any(indicator in text_lower for indicator in kinyarwanda_indicators):
            return 'kinyarwanda'
        
        # Check for French indicators
        french_indicators = ['je', 'le', 'la', 'des', 'ça', 'où', 'avec']
        if any(indicator in text_lower for indicator in french_indicators):
            return 'french'
        
        return 'english'
    
    def _preprocess_kinyarwanda(self, text: str) -> str:
        """Kinyarwanda-specific preprocessing"""
        # Remove common Kinyarwanda stop words
        words = text.split()
        words = [word for word in words if word not in self.kinyarwanda_stop_words]
        
        # Handle Kinyarwanda morphology (simplified)
        words = [self._stem_kinyarwanda_word(word) for word in words]
        
        return ' '.join(words)
    
    def _preprocess_french(self, text: str) -> str:
        """French-specific preprocessing"""
        # Remove French stop words
        words = text.split()
        words = [word for word in words if word not in self.french_stop_words]
        
        # Handle French accents normalization
        accent_mapping = {
            'é': 'e', 'è': 'e', 'ê': 'e', 'ë': 'e',
            'à': 'a', 'â': 'a', 'ä': 'a',
            'ô': 'o', 'ö': 'o',
            'ù': 'u', 'û': 'u', 'ü': 'u',
            'ç': 'c'
        }
        
        for accented, plain in accent_mapping.items():
            text = text.replace(accented, plain)
        
        return ' '.join(words)
    
    def _preprocess_english(self, text: str) -> str:
        """English-specific preprocessing"""
        # Basic English preprocessing
        words = text.split()
        
        # Remove common English stop words (basic set)
        english_stop_words = ['the', 'is', 'at', 'which', 'on', 'and', 'a', 'to', 'are']
        words = [word for word in words if word not in english_stop_words]
        
        return ' '.join(words)
    
    def _stem_kinyarwanda_word(self, word: str) -> str:
        """Simple Kinyarwanda stemming (basic implementation)"""
        # This is a simplified stemmer for Kinyarwanda
        # In production, you'd use a proper Kinyarwanda stemmer
        
        # Remove common prefixes
        prefixes = ['umu', 'aba', 'iki', 'ibi', 'aka', 'utu', 'uru', 'ama']
        for prefix in prefixes:
            if word.startswith(prefix) and len(word) > len(prefix) + 2:
                word = word[len(prefix):]
                break
        
        # Remove common suffixes
        suffixes = ['nye', 'we', 'ye', 'ho']
        for suffix in suffixes:
            if word.endswith(suffix) and len(word) > len(suffix) + 2:
                word = word[:-len(suffix)]
                break
        
        return word
    
    def _normalize_business_terms(self, text: str) -> str:
        """Normalize business-related terms"""
        words = text.split()
        normalized_words = []
        
        for word in words:
            # Check if word matches any business category
            normalized = word
            for category, synonyms in self.business_keywords_mapping.items():
                if word in synonyms:
                    normalized = category
                    break
            normalized_words.append(normalized)
        
        return ' '.join(normalized_words)
    
    def _normalize_locations(self, text: str) -> str:
        """Normalize location names"""
        words = text.split()
        normalized_words = []
        
        for word in words:
            normalized = word
            for standard_location, variants in self.location_mapping.items():
                if word in variants:
                    normalized = standard_location
                    break
            normalized_words.append(normalized)
        
        return ' '.join(normalized_words)
    
    def extract_features(self, texts: List[str], feature_type: str = 'tfidf') -> np.ndarray:
        """
        Extract features from text data
        """
        if feature_type == 'tfidf':
            vectorizer = TfidfVectorizer(
                max_features=5000,
                ngram_range=(1, 2),
                stop_words='english'
            )
            features = vectorizer.fit_transform(texts)
            return features.toarray()
        
        # Add more feature extraction methods as needed
        return np.array([])
    
    def preprocess_business_data(self, business_data: List[Dict]) -> pd.DataFrame:
        """
        Preprocess business data for training
        """
        df = pd.DataFrame(business_data)
        
        # Text preprocessing
        if 'description' in df.columns:
            df['processed_description'] = df['description'].apply(self.preprocess_text)
        
        if 'name' in df.columns:
            df['processed_name'] = df['name'].apply(self.preprocess_text)
        
        # Category encoding
        if 'category' in df.columns:
            le = LabelEncoder()
            df['category_encoded'] = le.fit_transform(df['category'])
        
        # Location processing
        if 'location' in df.columns:
            df['processed_location'] = df['location'].apply(self.preprocess_text)
        
        # Numerical feature scaling
        numerical_columns = ['rating', 'price_range', 'view_count']
        existing_numerical = [col for col in numerical_columns if col in df.columns]
        
        if existing_numerical:
            scaler = StandardScaler()
            df[existing_numerical] = scaler.fit_transform(df[existing_numerical])
        
        return df
    
    def create_training_pairs(self, data: List[Dict], pair_type: str = 'similarity') -> List[Dict]:
        """
        Create training pairs for various ML tasks
        """
        pairs = []
        
        if pair_type == 'similarity':
            # Create business similarity pairs
            for i, item1 in enumerate(data):
                for j, item2 in enumerate(data[i+1:], i+1):
                    similarity = self._calculate_similarity(item1, item2)
                    pairs.append({
                        'text1': item1.get('description', ''),
                        'text2': item2.get('description', ''),
                        'similarity': similarity
                    })
        
        elif pair_type == 'category':
            # Create category classification pairs
            for item in data:
                pairs.append({
                    'text': item.get('description', ''),
                    'category': item.get('category', 'unknown')
                })
        
        return pairs
    
    def _calculate_similarity(self, item1: Dict, item2: Dict) -> float:
        """
        Calculate similarity between two business items
        """
        # Simple similarity calculation based on category and features
        similarity = 0.0
        
        # Category similarity
        if item1.get('category') == item2.get('category'):
            similarity += 0.5
        
        # Location similarity
        if item1.get('location') == item2.get('location'):
            similarity += 0.3
        
        # Price range similarity
        if item1.get('price_range') == item2.get('price_range'):
            similarity += 0.2
        
        return min(similarity, 1.0)
    
    def augment_data(self, data: List[Dict]) -> List[Dict]:
        """
        Data augmentation for training
        """
        augmented_data = data.copy()
        
        for item in data:
            # Create variations of descriptions
            if 'description' in item:
                # Add paraphrased versions (simplified)
                variations = self._create_text_variations(item['description'])
                for variation in variations:
                    augmented_item = item.copy()
                    augmented_item['description'] = variation
                    augmented_data.append(augmented_item)
        
        return augmented_data
    
    def _create_text_variations(self, text: str) -> List[str]:
        """
        Create text variations for data augmentation
        """
        variations = []
        
        # Simple word replacement (in production, use proper paraphrasing)
        synonyms = {
            'good': ['great', 'excellent', 'nice'],
            'bad': ['poor', 'terrible', 'awful'],
            'restaurant': ['eatery', 'dining place', 'food place']
        }
        
        words = text.split()
        for synonym_word, replacements in synonyms.items():
            if synonym_word in words:
                for replacement in replacements:
                    new_text = text.replace(synonym_word, replacement)
                    variations.append(new_text)
        
        return variations
