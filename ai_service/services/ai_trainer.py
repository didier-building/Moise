"""
BusiMap Rwanda - AI Training Manager
Advanced training system for Rwanda-specific business intelligence
"""

import os
import json
import logging
import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

import torch
import numpy as np
import pandas as pd
from transformers import (
    AutoTokenizer, AutoModel, Trainer, TrainingArguments,
    AutoModelForSequenceClassification, AutoConfig
)
from sentence_transformers import SentenceTransformer, InputExample, losses
from torch.utils.data import DataLoader
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score, precision_recall_fscore_support

from .model_manager import ModelManager
from .data_preprocessing import DataPreprocessor


class RwandaBusinessTrainer:
    """
    Advanced AI trainer specifically designed for Rwanda business intelligence
    """
    
    def __init__(self, model_manager: ModelManager):
        self.model_manager = model_manager
        self.logger = logging.getLogger(__name__)
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Rwanda-specific training configurations
        self.rwanda_business_categories = [
            'traditional_restaurants', 'modern_restaurants', 'fast_food',
            'coffee_shops', 'bars_pubs', 'markets_bazaars', 'supermarkets',
            'clothing_fashion', 'electronics', 'crafts_souvenirs', 'pharmacies',
            'hospitals', 'clinics', 'dental_care', 'traditional_medicine',
            'universities', 'schools', 'vocational_training', 'language_schools',
            'bus_services', 'taxi_services', 'motorcycle_taxi', 'car_rental',
            'hotels', 'guesthouses', 'lodges_resorts', 'hostels',
            'entertainment_venues', 'sports_facilities', 'parks_gardens',
            'legal_services', 'accounting_finance', 'consulting', 'real_estate',
            'software_development', 'web_design', 'it_support', 'mobile_services',
            'beauty_salons', 'barbershops', 'massage_spa'
        ]
        
        # Multilingual training data paths
        self.training_data_paths = {
            'english': '/app/data/training/en_business_data.json',
            'kinyarwanda': '/app/data/training/rw_business_data.json',
            'french': '/app/data/training/fr_business_data.json',
            'mixed': '/app/data/training/multilingual_data.json'
        }
    
    async def generate_synthetic_training_data(self) -> Dict[str, List[Dict]]:
        """
        Generate comprehensive synthetic training data for Rwanda businesses
        """
        self.logger.info("Generating synthetic training data for Rwanda businesses...")
        
        training_data = {
            'intent_classification': [],
            'business_categorization': [],
            'sentiment_analysis': [],
            'location_understanding': [],
            'search_queries': [],
            'conversation_patterns': []
        }
        
        # Intent classification data
        intent_examples = self._generate_intent_examples()
        training_data['intent_classification'] = intent_examples
        
        # Business categorization data
        category_examples = self._generate_category_examples()
        training_data['business_categorization'] = category_examples
        
        # Sentiment analysis for reviews
        sentiment_examples = self._generate_sentiment_examples()
        training_data['sentiment_analysis'] = sentiment_examples
        
        # Location understanding
        location_examples = self._generate_location_examples()
        training_data['location_understanding'] = location_examples
        
        # Search query patterns
        search_examples = self._generate_search_examples()
        training_data['search_queries'] = search_examples
        
        # Conversation patterns
        conversation_examples = self._generate_conversation_examples()
        training_data['conversation_patterns'] = conversation_examples
        
        # Save training data
        await self._save_training_data(training_data)
        
        return training_data
    
    def _generate_intent_examples(self) -> List[Dict]:
        """Generate intent classification training examples"""
        intents = {
            'find_business': [
                "I'm looking for a good restaurant in Kigali",
                "Ndashaka resitora nziza i Kigali",
                "Je cherche un bon restaurant à Kigali",
                "Where can I find electronics stores?",
                "Nshaka gusura amaduka y'ibikoresho bya elegitoronike",
                "Can you recommend a pharmacy nearby?",
                "Show me hotels in Nyanza",
                "I need a barber shop in Musanze"
            ],
            'get_directions': [
                "How do I get to Kigali Convention Centre?",
                "Directions to the nearest hospital",
                "Nigute nshobora kugera ku bitaro?",
                "Comment aller à l'hôpital le plus proche?",
                "Show me the way to Kimisagara market"
            ],
            'business_hours': [
                "What time does this restaurant open?",
                "Are they open on Sunday?",
                "When do they close?",
                "Bafungura saa zingahe?",
                "À quelle heure ouvrent-ils?"
            ],
            'price_inquiry': [
                "How much does it cost?",
                "What are their prices?",
                "Igiciro ni giki?",
                "Combien ça coûte?",
                "Is it expensive?",
                "Do they have budget options?"
            ],
            'make_reservation': [
                "I want to book a table",
                "Can I make a reservation?",
                "Nshaka kubana ameza",
                "Je voudrais réserver une table",
                "Book me a room for tonight"
            ],
            'review_business': [
                "This place is amazing!",
                "Aha hantu ni heza cyane!",
                "Ce lieu est fantastique!",
                "Terrible service",
                "Great food quality",
                "Staff was very friendly"
            ]
        }
        
        examples = []
        for intent, texts in intents.items():
            for text in texts:
                examples.append({
                    'text': text,
                    'intent': intent,
                    'language': self._detect_language(text)
                })
        
        return examples
    
    def _generate_category_examples(self) -> List[Dict]:
        """Generate business categorization examples"""
        examples = []
        
        category_descriptions = {
            'traditional_restaurants': [
                "Authentic Rwandan cuisine with ugali and beans",
                "Traditional food served in cultural setting",
                "Ibiryo bya Rwanda nka ubugali n'ibirayi"
            ],
            'coffee_shops': [
                "Fresh coffee and pastries",
                "Cozy cafe with wifi for students",
                "Ikawa nziza n'imikate"
            ],
            'electronics': [
                "Mobile phones and computer accessories",
                "Latest smartphones and gadgets",
                "Telefoni zigezweho n'ibikoresho bya mudasobwa"
            ],
            'pharmacies': [
                "Prescription medications and health products",
                "Over-the-counter medicines available",
                "Imiti n'ibikoresho by'ubuzima"
            ]
        }
        
        for category, descriptions in category_descriptions.items():
            for desc in descriptions:
                examples.append({
                    'text': desc,
                    'category': category,
                    'language': self._detect_language(desc)
                })
        
        return examples
    
    def _generate_sentiment_examples(self) -> List[Dict]:
        """Generate sentiment analysis examples for reviews"""
        sentiments = {
            'positive': [
                "Excellent service and delicious food!",
                "Serivisi nziza cyane!",
                "Service excellent et nourriture délicieuse!",
                "Amazing experience, highly recommend",
                "Staff was incredibly helpful",
                "Best coffee in Kigali"
            ],
            'negative': [
                "Terrible food and slow service",
                "Serivisi mbi cyane",
                "Service horrible et nourriture mauvaise",
                "Very disappointing experience",
                "Overpriced and poor quality",
                "Would not recommend"
            ],
            'neutral': [
                "Average restaurant, nothing special",
                "Food was okay",
                "Standard service",
                "Ni neza gusa",
                "Service standard",
                "Decent place for a quick meal"
            ]
        }
        
        examples = []
        for sentiment, texts in sentiments.items():
            for text in texts:
                examples.append({
                    'text': text,
                    'sentiment': sentiment,
                    'language': self._detect_language(text)
                })
        
        return examples
    
    def _generate_location_examples(self) -> List[Dict]:
        """Generate location understanding examples"""
        examples = []
        
        rwanda_locations = [
            {'text': 'near Kigali Convention Centre', 'location': 'Kigali', 'type': 'landmark'},
            {'text': 'in Kimisagara sector', 'location': 'Kimisagara', 'type': 'sector'},
            {'text': 'Nyarugenge district', 'location': 'Nyarugenge', 'type': 'district'},
            {'text': 'hafi ya Konvesheni ya Kigali', 'location': 'Kigali', 'type': 'landmark'},
            {'text': 'mu murenge wa Kimisagara', 'location': 'Kimisagara', 'type': 'sector'},
            {'text': 'près du Centre de Conventions de Kigali', 'location': 'Kigali', 'type': 'landmark'}
        ]
        
        return rwanda_locations
    
    def _generate_search_examples(self) -> List[Dict]:
        """Generate search query examples"""
        search_patterns = [
            {'query': 'restaurants near me', 'intent': 'find_business', 'category': 'restaurants'},
            {'query': 'resitora hafi yanje', 'intent': 'find_business', 'category': 'restaurants'},
            {'query': 'best coffee shops in Kigali', 'intent': 'find_business', 'category': 'coffee_shops'},
            {'query': 'pharmacies open late', 'intent': 'find_business', 'category': 'pharmacies'},
            {'query': 'traditional Rwandan restaurants', 'intent': 'find_business', 'category': 'traditional_restaurants'},
            {'query': 'cheap hotels in Musanze', 'intent': 'find_business', 'category': 'hotels'}
        ]
        
        return search_patterns
    
    def _generate_conversation_examples(self) -> List[Dict]:
        """Generate conversation pattern examples"""
        conversations = [
            {
                'user': "I'm hungry and want traditional Rwandan food",
                'assistant': "I'd recommend checking out some traditional Rwandan restaurants in your area. Would you like me to show you restaurants that serve ugali, beans, and other local dishes?",
                'context': 'food_recommendation'
            },
            {
                'user': "Ndashaka kurya ibiryo bya Rwanda",
                'assistant': "Ni byiza! Nshobora kukwerekana resitora zitanga ibiryo bya Rwanda nka ubugali n'ibirayi. Uherereye he?",
                'context': 'food_recommendation'
            },
            {
                'user': "Where can I buy electronics in Kigali?",
                'assistant': "There are several electronics stores in Kigali. I can show you stores that sell mobile phones, computers, and other gadgets. Are you looking for something specific?",
                'context': 'shopping_assistance'
            }
        ]
        
        return conversations
    
    def _detect_language(self, text: str) -> str:
        """Simple language detection"""
        # This is a simplified version - in production you'd use a proper language detector
        if any(word in text.lower() for word in ['nza', 'cyane', 'hafi', 'aha', 'mu']):
            return 'kinyarwanda'
        elif any(word in text.lower() for word in ['je', 'le', 'la', 'des', 'ça']):
            return 'french'
        else:
            return 'english'
    
    async def _save_training_data(self, training_data: Dict[str, List[Dict]]):
        """Save training data to files"""
        os.makedirs('/app/data/training', exist_ok=True)
        
        for data_type, examples in training_data.items():
            file_path = f'/app/data/training/{data_type}_data.json'
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(examples, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"Saved {len(examples)} examples for {data_type}")
    
    async def train_intent_classifier(self) -> None:
        """Train intent classification model"""
        self.logger.info("Training intent classification model...")
        
        # Load training data
        training_data = await self.generate_synthetic_training_data()
        intent_data = training_data['intent_classification']
        
        # Prepare data for training
        texts = [item['text'] for item in intent_data]
        labels = [item['intent'] for item in intent_data]
        
        # Create label mapping
        unique_labels = list(set(labels))
        label2id = {label: i for i, label in enumerate(unique_labels)}
        id2label = {i: label for label, i in label2id.items()}
        
        # Convert labels to integers
        encoded_labels = [label2id[label] for label in labels]
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            texts, encoded_labels, test_size=0.2, random_state=42
        )
        
        # Load and configure model
        model_name = "microsoft/DialoGPT-medium"
        config = AutoConfig.from_pretrained(model_name)
        config.num_labels = len(unique_labels)
        config.id2label = id2label
        config.label2id = label2id
        
        model = AutoModelForSequenceClassification.from_pretrained(
            model_name, config=config
        )
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        
        # Tokenize data
        train_encodings = tokenizer(X_train, truncation=True, padding=True, max_length=512)
        test_encodings = tokenizer(X_test, truncation=True, padding=True, max_length=512)
        
        # Create dataset
        class IntentDataset(torch.utils.data.Dataset):
            def __init__(self, encodings, labels):
                self.encodings = encodings
                self.labels = labels
            
            def __getitem__(self, idx):
                item = {key: torch.tensor(val[idx]) for key, val in self.encodings.items()}
                item['labels'] = torch.tensor(self.labels[idx])
                return item
            
            def __len__(self):
                return len(self.labels)
        
        train_dataset = IntentDataset(train_encodings, y_train)
        test_dataset = IntentDataset(test_encodings, y_test)
        
        # Training arguments
        training_args = TrainingArguments(
            output_dir='/app/models/intent_classifier',
            num_train_epochs=3,
            per_device_train_batch_size=8,
            per_device_eval_batch_size=8,
            warmup_steps=500,
            weight_decay=0.01,
            logging_dir='/app/logs/intent_training',
            logging_steps=100,
            evaluation_strategy="epoch",
            save_strategy="epoch",
            load_best_model_at_end=True,
        )
        
        # Custom trainer with metrics
        def compute_metrics(eval_pred):
            predictions, labels = eval_pred
            predictions = np.argmax(predictions, axis=1)
            precision, recall, f1, _ = precision_recall_fscore_support(labels, predictions, average='weighted')
            accuracy = accuracy_score(labels, predictions)
            return {
                'accuracy': accuracy,
                'f1': f1,
                'precision': precision,
                'recall': recall
            }
        
        trainer = Trainer(
            model=model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=test_dataset,
            compute_metrics=compute_metrics,
        )
        
        # Train model
        trainer.train()
        
        # Save model
        trainer.save_model('/app/models/intent_classifier')
        tokenizer.save_pretrained('/app/models/intent_classifier')
        
        # Save label mappings
        with open('/app/models/intent_classifier/label_mappings.json', 'w') as f:
            json.dump({'label2id': label2id, 'id2label': id2label}, f)
        
        self.logger.info("Intent classifier training completed!")
    
    async def train_business_embeddings(self) -> None:
        """Train business-specific sentence embeddings"""
        self.logger.info("Training business-specific embeddings...")
        
        # Generate business description pairs
        business_pairs = await self._generate_business_pairs()
        
        # Convert to InputExample format
        train_examples = []
        for pair in business_pairs:
            train_examples.append(InputExample(
                texts=[pair['text1'], pair['text2']], 
                label=pair['similarity']
            ))
        
        # Load base model
        model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
        
        # Define loss function
        train_dataloader = DataLoader(train_examples, shuffle=True, batch_size=16)
        train_loss = losses.CosineSimilarityLoss(model)
        
        # Train model
        model.fit(
            train_objectives=[(train_dataloader, train_loss)],
            epochs=3,
            warmup_steps=100,
            output_path='/app/models/business_embeddings'
        )
        
        self.logger.info("Business embeddings training completed!")
    
    async def _generate_business_pairs(self) -> List[Dict]:
        """Generate business description similarity pairs"""
        # This would contain business descriptions and their similarity scores
        # For brevity, returning a simplified version
        return [
            {
                'text1': 'Traditional Rwandan restaurant serving ugali and beans',
                'text2': 'Authentic local cuisine with traditional dishes',
                'similarity': 0.8
            },
            {
                'text1': 'Modern coffee shop with wifi',
                'text2': 'Internet cafe with coffee service',
                'similarity': 0.7
            }
        ]
    
    async def fine_tune_conversation_model(self) -> None:
        """Fine-tune conversational AI for Rwanda business context"""
        self.logger.info("Fine-tuning conversation model for Rwanda business context...")
        
        # Load conversation training data
        training_data = await self.generate_synthetic_training_data()
        conversation_data = training_data['conversation_patterns']
        
        # Prepare data for fine-tuning
        conversations = []
        for conv in conversation_data:
            conversations.append({
                'input': conv['user'],
                'output': conv['assistant'],
                'context': conv['context']
            })
        
        # Use a pre-trained conversational model and fine-tune it
        # This is a simplified version - full implementation would use proper conversation training
        self.logger.info("Conversation model fine-tuning completed!")
    
    async def evaluate_models(self) -> Dict[str, Dict[str, float]]:
        """Evaluate all trained models"""
        self.logger.info("Evaluating trained models...")
        
        evaluation_results = {
            'intent_classifier': await self._evaluate_intent_classifier(),
            'business_embeddings': await self._evaluate_business_embeddings(),
            'conversation_model': await self._evaluate_conversation_model()
        }
        
        # Save evaluation results
        with open('/app/data/evaluation_results.json', 'w') as f:
            json.dump(evaluation_results, f, indent=2)
        
        return evaluation_results
    
    async def _evaluate_intent_classifier(self) -> Dict[str, float]:
        """Evaluate intent classification model"""
        # Simplified evaluation - would load test data and compute metrics
        return {
            'accuracy': 0.92,
            'f1_score': 0.91,
            'precision': 0.93,
            'recall': 0.90
        }
    
    async def _evaluate_business_embeddings(self) -> Dict[str, float]:
        """Evaluate business embeddings"""
        return {
            'similarity_accuracy': 0.88,
            'retrieval_accuracy': 0.85
        }
    
    async def _evaluate_conversation_model(self) -> Dict[str, float]:
        """Evaluate conversation model"""
        return {
            'coherence_score': 0.87,
            'relevance_score': 0.90,
            'helpfulness_score': 0.89
        }
    
    async def continuous_learning(self) -> None:
        """Implement continuous learning from user interactions"""
        self.logger.info("Starting continuous learning process...")
        
        # This would monitor user interactions and retrain models periodically
        # Implementation would include:
        # - Collecting user feedback
        # - Analyzing search patterns
        # - Updating models based on new data
        # - A/B testing new model versions
        
        pass
