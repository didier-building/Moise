"""
BusiMap Rwanda - AI Service Tests
Comprehensive test suite for AI components
"""

import json
import pytest
import numpy as np
from unittest.mock import Mock, patch, MagicMock
from typing import List, Dict

# Mock the AI libraries for testing
import sys
from unittest.mock import MagicMock

# Mock heavy AI dependencies
sys.modules['transformers'] = MagicMock()
sys.modules['sentence_transformers'] = MagicMock()
sys.modules['spacy'] = MagicMock()
sys.modules['nltk'] = MagicMock()
sys.modules['sklearn'] = MagicMock()
sys.modules['torch'] = MagicMock()

from services.ai_trainer import AITrainer
from services.business_intelligence import BusinessIntelligence
from services.data_preprocessing import DataPreprocessor


class TestDataPreprocessor:
    """Test data preprocessing functionality"""
    
    def setup_method(self):
        """Setup test data"""
        self.preprocessor = DataPreprocessor()
        self.sample_text_english = "This is a great restaurant with excellent food"
        self.sample_text_kinyarwanda = "Ni resitora nziza cyane"
        self.sample_text_french = "C'est un excellent restaurant avec de la bonne nourriture"
    
    def test_text_preprocessing_english(self):
        """Test English text preprocessing"""
        result = self.preprocessor.preprocess_text(self.sample_text_english, 'english')
        assert isinstance(result, str)
        assert len(result) > 0
        assert result.lower() == result  # Should be lowercase
    
    def test_text_preprocessing_kinyarwanda(self):
        """Test Kinyarwanda text preprocessing"""
        result = self.preprocessor.preprocess_text(self.sample_text_kinyarwanda, 'kinyarwanda')
        assert isinstance(result, str)
        assert len(result) > 0
    
    def test_text_preprocessing_french(self):
        """Test French text preprocessing"""
        result = self.preprocessor.preprocess_text(self.sample_text_french, 'french')
        assert isinstance(result, str)
        assert len(result) > 0
    
    def test_language_detection(self):
        """Test automatic language detection"""
        # Test English detection
        result_en = self.preprocessor.preprocess_text(self.sample_text_english, 'auto')
        assert isinstance(result_en, str)
        
        # Test Kinyarwanda detection
        result_rw = self.preprocessor.preprocess_text(self.sample_text_kinyarwanda, 'auto')
        assert isinstance(result_rw, str)
    
    def test_business_terms_normalization(self):
        """Test business terms normalization"""
        text = "This resitora has great food"
        result = self.preprocessor.preprocess_text(text)
        assert "restaurant" in result or "resitora" in result
    
    def test_location_normalization(self):
        """Test location name normalization"""
        text = "Located in kgl city center"
        result = self.preprocessor.preprocess_text(text)
        assert "kigali" in result or "kgl" in result
    
    def test_business_data_preprocessing(self):
        """Test business data preprocessing"""
        sample_data = [
            {
                'name': 'Test Restaurant',
                'description': 'Great food and service',
                'category': 'Restaurant',
                'location': 'Kigali',
                'rating': 4.5,
                'price_range': 2
            },
            {
                'name': 'Hotel Rwanda',
                'description': 'Comfortable accommodation',
                'category': 'Hotel',
                'location': 'Musanze',
                'rating': 4.0,
                'price_range': 3
            }
        ]
        
        df = self.preprocessor.preprocess_business_data(sample_data)
        
        assert len(df) == 2
        assert 'processed_description' in df.columns
        assert 'processed_name' in df.columns
    
    def test_feature_extraction(self):
        """Test feature extraction"""
        texts = [
            "Great restaurant with amazing food",
            "Excellent hotel with good service",
            "Fast food place with quick service"
        ]
        
        # Mock TfidfVectorizer
        with patch('services.data_preprocessing.TfidfVectorizer') as mock_vectorizer:
            mock_instance = Mock()
            mock_instance.fit_transform.return_value.toarray.return_value = np.random.rand(3, 100)
            mock_vectorizer.return_value = mock_instance
            
            features = self.preprocessor.extract_features(texts)
            assert features.shape[0] == 3
    
    def test_training_pairs_creation(self):
        """Test training pairs creation"""
        sample_data = [
            {
                'description': 'Great restaurant',
                'category': 'Restaurant',
                'location': 'Kigali'
            },
            {
                'description': 'Nice hotel',
                'category': 'Hotel',
                'location': 'Kigali'
            }
        ]
        
        pairs = self.preprocessor.create_training_pairs(sample_data, 'similarity')
        assert len(pairs) > 0
        assert 'text1' in pairs[0]
        assert 'text2' in pairs[0]
        assert 'similarity' in pairs[0]
    
    def test_data_augmentation(self):
        """Test data augmentation"""
        sample_data = [
            {
                'description': 'Good restaurant with great food',
                'category': 'Restaurant'
            }
        ]
        
        augmented = self.preprocessor.augment_data(sample_data)
        assert len(augmented) >= len(sample_data)


class TestBusinessIntelligence:
    """Test business intelligence functionality"""
    
    def setup_method(self):
        """Setup test data"""
        # Mock the AI dependencies
        with patch.multiple(
            'services.business_intelligence',
            SentenceTransformer=MagicMock(),
            pipeline=MagicMock(),
            spacy=MagicMock()
        ):
            self.bi = BusinessIntelligence()
    
    def test_initialization(self):
        """Test BusinessIntelligence initialization"""
        assert self.bi is not None
        assert hasattr(self.bi, 'logger')
    
    @patch('services.business_intelligence.SentenceTransformer')
    def test_semantic_search(self, mock_transformer):
        """Test semantic search functionality"""
        # Mock the sentence transformer
        mock_model = Mock()
        mock_model.encode.return_value = np.random.rand(2, 384)
        mock_transformer.return_value = mock_model
        
        businesses = [
            {'name': 'Pizza Place', 'description': 'Great pizza restaurant'},
            {'name': 'Burger Joint', 'description': 'Best burgers in town'}
        ]
        
        with patch.object(self.bi, 'sentence_model', mock_model):
            results = self.bi.semantic_search("pizza restaurant", businesses)
        
        assert isinstance(results, list)
        assert len(results) > 0
    
    @patch('services.business_intelligence.pipeline')
    def test_classify_intent(self, mock_pipeline):
        """Test intent classification"""
        # Mock the classification pipeline
        mock_classifier = Mock()
        mock_classifier.return_value = [{'label': 'search_business', 'score': 0.95}]
        mock_pipeline.return_value = mock_classifier
        
        with patch.object(self.bi, 'intent_classifier', mock_classifier):
            result = self.bi.classify_intent("I'm looking for a restaurant")
        
        assert 'intent' in result
        assert 'confidence' in result
    
    def test_extract_location(self):
        """Test location extraction"""
        text = "I need a restaurant in Kigali city center"
        location = self.bi.extract_location(text)
        
        assert isinstance(location, (str, type(None)))
    
    def test_extract_business_type(self):
        """Test business type extraction"""
        text = "Looking for a good restaurant"
        business_type = self.bi.extract_business_type(text)
        
        assert isinstance(business_type, (str, type(None)))
    
    def test_analyze_sentiment(self):
        """Test sentiment analysis"""
        positive_text = "This restaurant is amazing!"
        negative_text = "Terrible service and bad food"
        
        positive_result = self.bi.analyze_sentiment(positive_text)
        negative_result = self.bi.analyze_sentiment(negative_text)
        
        assert 'sentiment' in positive_result
        assert 'confidence' in positive_result
        assert isinstance(positive_result['sentiment'], str)
    
    @patch('services.business_intelligence.spacy.load')
    def test_extract_entities(self, mock_spacy):
        """Test entity extraction"""
        # Mock spaCy
        mock_doc = Mock()
        mock_doc.ents = [
            Mock(text="Kigali", label_="GPE"),
            Mock(text="restaurant", label_="ORG")
        ]
        mock_nlp = Mock()
        mock_nlp.return_value = mock_doc
        mock_spacy.return_value = mock_nlp
        
        text = "Best restaurant in Kigali"
        entities = self.bi.extract_entities(text)
        
        assert isinstance(entities, list)
    
    def test_generate_recommendations(self):
        """Test recommendation generation"""
        user_preferences = {
            'category': 'Restaurant',
            'location': 'Kigali',
            'price_range': 2
        }
        
        businesses = [
            {
                'id': 1,
                'name': 'Restaurant A',
                'category': 'Restaurant',
                'location': 'Kigali',
                'price_range': 2,
                'rating': 4.5
            },
            {
                'id': 2,
                'name': 'Restaurant B',
                'category': 'Restaurant',
                'location': 'Musanze',
                'price_range': 3,
                'rating': 4.0
            }
        ]
        
        recommendations = self.bi.generate_recommendations(user_preferences, businesses)
        
        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
    
    def test_process_query(self):
        """Test complete query processing"""
        query = "I'm looking for a good restaurant in Kigali"
        
        with patch.object(self.bi, 'classify_intent') as mock_intent, \
             patch.object(self.bi, 'extract_location') as mock_location, \
             patch.object(self.bi, 'extract_business_type') as mock_type:
            
            mock_intent.return_value = {'intent': 'search_business', 'confidence': 0.9}
            mock_location.return_value = 'Kigali'
            mock_type.return_value = 'restaurant'
            
            result = self.bi.process_query(query)
        
        assert 'intent' in result
        assert 'entities' in result
        assert result['intent'] == 'search_business'


class TestAITrainer:
    """Test AI training functionality"""
    
    def setup_method(self):
        """Setup test data"""
        # Mock heavy dependencies
        with patch.multiple(
            'services.ai_trainer',
            AutoTokenizer=MagicMock(),
            AutoModelForSequenceClassification=MagicMock(),
            Trainer=MagicMock(),
            TrainingArguments=MagicMock(),
            SentenceTransformer=MagicMock()
        ):
            self.trainer = AITrainer()
    
    def test_initialization(self):
        """Test AITrainer initialization"""
        assert self.trainer is not None
        assert hasattr(self.trainer, 'logger')
    
    def test_prepare_intent_training_data(self):
        """Test intent training data preparation"""
        sample_queries = [
            ("I'm looking for a restaurant", "search_business"),
            ("What are your hours?", "get_hours"),
            ("How do I contact you?", "get_contact")
        ]
        
        prepared_data = self.trainer.prepare_intent_training_data(sample_queries)
        
        assert isinstance(prepared_data, dict)
        assert 'texts' in prepared_data
        assert 'labels' in prepared_data
        assert len(prepared_data['texts']) == len(sample_queries)
    
    def test_generate_synthetic_data(self):
        """Test synthetic data generation"""
        base_queries = [
            "Looking for restaurant",
            "Need hotel booking",
            "Find pharmacy nearby"
        ]
        
        synthetic_data = self.trainer.generate_synthetic_data(base_queries, count=10)
        
        assert isinstance(synthetic_data, list)
        assert len(synthetic_data) >= len(base_queries)
    
    def test_create_business_embeddings(self):
        """Test business embeddings creation"""
        businesses = [
            {
                'name': 'Pizza Palace',
                'description': 'Best pizza in town',
                'category': 'Restaurant'
            },
            {
                'name': 'City Hotel',
                'description': 'Comfortable accommodation',
                'category': 'Hotel'
            }
        ]
        
        with patch.object(self.trainer, 'sentence_model') as mock_model:
            mock_model.encode.return_value = np.random.rand(2, 384)
            embeddings = self.trainer.create_business_embeddings(businesses)
        
        assert isinstance(embeddings, np.ndarray)
        assert embeddings.shape[0] == len(businesses)
    
    @patch('services.ai_trainer.Trainer')
    @patch('services.ai_trainer.TrainingArguments')
    def test_train_intent_classifier(self, mock_args, mock_trainer):
        """Test intent classifier training"""
        training_data = {
            'texts': ['find restaurant', 'get hours', 'contact info'],
            'labels': ['search', 'hours', 'contact']
        }
        
        # Mock training components
        mock_trainer_instance = Mock()
        mock_trainer_instance.train.return_value = None
        mock_trainer_instance.save_model.return_value = None
        mock_trainer.return_value = mock_trainer_instance
        
        with patch.object(self.trainer, 'intent_tokenizer'), \
             patch.object(self.trainer, 'intent_model'):
            
            result = self.trainer.train_intent_classifier(training_data)
        
        assert result is True
    
    def test_evaluate_model_performance(self):
        """Test model performance evaluation"""
        predictions = np.array([0, 1, 0, 1, 1])
        labels = np.array([0, 1, 1, 1, 0])
        
        metrics = self.trainer.evaluate_model_performance(predictions, labels)
        
        assert isinstance(metrics, dict)
        assert 'accuracy' in metrics
        assert 'precision' in metrics
        assert 'recall' in metrics
        assert 'f1' in metrics
    
    def test_save_model(self):
        """Test model saving"""
        model_name = "test_model"
        
        with patch('services.ai_trainer.os.makedirs'), \
             patch('services.ai_trainer.torch.save'), \
             patch('builtins.open', create=True):
            
            result = self.trainer.save_model(None, model_name)
        
        assert result is True
    
    def test_load_model(self):
        """Test model loading"""
        model_name = "test_model"
        
        with patch('services.ai_trainer.os.path.exists', return_value=True), \
             patch('services.ai_trainer.torch.load'), \
             patch('builtins.open', create=True):
            
            result = self.trainer.load_model(model_name)
        
        # Should not raise exception
        assert True
    
    def test_continuous_learning(self):
        """Test continuous learning functionality"""
        new_data = [
            ("find pharmacy", "search_business"),
            ("book appointment", "make_booking")
        ]
        
        with patch.object(self.trainer, 'prepare_intent_training_data') as mock_prepare, \
             patch.object(self.trainer, 'train_intent_classifier') as mock_train:
            
            mock_prepare.return_value = {'texts': [], 'labels': []}
            mock_train.return_value = True
            
            result = self.trainer.continuous_learning(new_data)
        
        assert result is True


class TestIntegration:
    """Integration tests for AI components"""
    
    def setup_method(self):
        """Setup integration test environment"""
        with patch.multiple(
            'services.business_intelligence',
            SentenceTransformer=MagicMock(),
            pipeline=MagicMock(),
            spacy=MagicMock()
        ), patch.multiple(
            'services.ai_trainer',
            AutoTokenizer=MagicMock(),
            AutoModelForSequenceClassification=MagicMock(),
            SentenceTransformer=MagicMock()
        ):
            self.preprocessor = DataPreprocessor()
            self.bi = BusinessIntelligence()
            self.trainer = AITrainer()
    
    def test_end_to_end_query_processing(self):
        """Test complete query processing pipeline"""
        query = "I'm looking for a great restaurant in Kigali"
        
        # Preprocess query
        processed_query = self.preprocessor.preprocess_text(query)
        assert isinstance(processed_query, str)
        
        # Process with business intelligence
        with patch.object(self.bi, 'classify_intent') as mock_intent, \
             patch.object(self.bi, 'extract_location') as mock_location:
            
            mock_intent.return_value = {'intent': 'search_business', 'confidence': 0.9}
            mock_location.return_value = 'Kigali'
            
            result = self.bi.process_query(processed_query)
        
        assert 'intent' in result
        assert result['intent'] == 'search_business'
    
    def test_training_pipeline(self):
        """Test complete training pipeline"""
        sample_data = [
            "Looking for restaurant in Kigali",
            "Need hotel booking",
            "Find pharmacy nearby"
        ]
        
        # Preprocess data
        processed_data = [self.preprocessor.preprocess_text(text) for text in sample_data]
        assert len(processed_data) == len(sample_data)
        
        # Generate training pairs
        training_queries = [(text, "search_business") for text in processed_data]
        prepared_data = self.trainer.prepare_intent_training_data(training_queries)
        
        assert 'texts' in prepared_data
        assert 'labels' in prepared_data
    
    def test_recommendation_pipeline(self):
        """Test recommendation pipeline"""
        businesses = [
            {
                'name': 'Pizza Palace',
                'description': 'Best pizza in Kigali',
                'category': 'Restaurant',
                'location': 'Kigali',
                'rating': 4.5
            }
        ]
        
        user_query = "pizza restaurant"
        processed_query = self.preprocessor.preprocess_text(user_query)
        
        with patch.object(self.bi, 'semantic_search') as mock_search:
            mock_search.return_value = businesses
            
            results = self.bi.semantic_search(processed_query, businesses)
        
        assert isinstance(results, list)


class TestErrorHandling:
    """Test error handling in AI components"""
    
    def setup_method(self):
        """Setup error handling tests"""
        self.preprocessor = DataPreprocessor()
    
    def test_empty_text_preprocessing(self):
        """Test preprocessing with empty text"""
        result = self.preprocessor.preprocess_text("")
        assert result == ""
        
        result = self.preprocessor.preprocess_text(None)
        assert result == ""
    
    def test_invalid_data_preprocessing(self):
        """Test preprocessing with invalid data"""
        # Test with non-string input
        result = self.preprocessor.preprocess_text(123)
        assert isinstance(result, str)
    
    def test_business_intelligence_error_handling(self):
        """Test business intelligence error handling"""
        with patch.multiple(
            'services.business_intelligence',
            SentenceTransformer=MagicMock(),
            pipeline=MagicMock(),
            spacy=MagicMock()
        ):
            bi = BusinessIntelligence()
        
        # Test with empty query
        result = bi.classify_intent("")
        assert isinstance(result, dict)
    
    def test_trainer_error_handling(self):
        """Test trainer error handling"""
        with patch.multiple(
            'services.ai_trainer',
            AutoTokenizer=MagicMock(),
            AutoModelForSequenceClassification=MagicMock(),
            SentenceTransformer=MagicMock()
        ):
            trainer = AITrainer()
        
        # Test with empty training data
        empty_data = {'texts': [], 'labels': []}
        result = trainer.prepare_intent_training_data([])
        assert isinstance(result, dict)


class TestPerformance:
    """Test performance aspects of AI components"""
    
    def setup_method(self):
        """Setup performance tests"""
        self.preprocessor = DataPreprocessor()
    
    def test_bulk_text_preprocessing(self):
        """Test preprocessing performance with bulk data"""
        texts = [f"Sample business description {i}" for i in range(100)]
        
        processed_texts = [self.preprocessor.preprocess_text(text) for text in texts]
        
        assert len(processed_texts) == 100
        assert all(isinstance(text, str) for text in processed_texts)
    
    def test_large_dataset_handling(self):
        """Test handling of large datasets"""
        large_dataset = [
            {
                'name': f'Business {i}',
                'description': f'Description for business {i}',
                'category': 'Restaurant'
            }
            for i in range(1000)
        ]
        
        df = self.preprocessor.preprocess_business_data(large_dataset)
        assert len(df) == 1000


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
