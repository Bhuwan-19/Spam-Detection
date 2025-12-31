import pickle
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
import re
import os
import requests
import io

# Download NLTK data
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
except:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)

class LocalSpamDetector:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=3000, stop_words='english')
        self.classifier = RandomForestClassifier(n_estimators=100, random_state=42)
        self.stemmer = PorterStemmer()
        self.stop_words = set(stopwords.words('english'))
        self.is_trained = False
        
    def preprocess_text(self, text):
        """Preprocess the text for classification"""
        if not isinstance(text, str):
            return ""
            
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters and numbers
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        
        # Tokenize
        tokens = text.split()
        
        # Remove stopwords and stem
        tokens = [self.stemmer.stem(word) for word in tokens if word not in self.stop_words]
        
        return ' '.join(tokens)
    
    def train(self, X, y):
        """Train the model with sample data"""
        # Preprocess all texts
        processed_texts = [self.preprocess_text(str(text)) for text in X]
        
        # Vectorize
        X_vectorized = self.vectorizer.fit_transform(processed_texts)
        
        # Train classifier
        self.classifier.fit(X_vectorized, y)
        self.is_trained = True
        
        # Save the model
        self.save_model()
        
    def predict(self, text):
        """Predict if text is spam or ham"""
        if not self.is_trained:
            # Load or train with default data
            self.load_or_train_default()
        
        # Preprocess text
        processed_text = self.preprocess_text(text)
        
        # Vectorize
        text_vectorized = self.vectorizer.transform([processed_text])
        
        # Predict
        prediction = self.classifier.predict(text_vectorized)[0]
        probabilities = self.classifier.predict_proba(text_vectorized)[0]
        
        confidence = max(probabilities)
        
        return prediction, confidence
    
    def save_model(self):
        """Save the trained model to disk"""
        # Create models directory if it doesn't exist
        os.makedirs('models', exist_ok=True)
        
        model_data = {
            'vectorizer': self.vectorizer,
            'classifier': self.classifier,
            'is_trained': self.is_trained
        }
        
        with open('models/local_model.pkl', 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_model(self):
        """Load the trained model from disk"""
        try:
            with open('models/local_model.pkl', 'rb') as f:
                model_data = pickle.load(f)
                self.vectorizer = model_data['vectorizer']
                self.classifier = model_data['classifier']
                self.is_trained = model_data['is_trained']
            return True
        except FileNotFoundError:
            return False
    
    def load_or_train_default(self):
        """Load existing model or train with default data"""
        if not self.load_model():
            print("Training local model with default data...")
            try:
                # Try to load sample data
                sample_data = {
                    'text': [
                        "WINNER!! You've been selected for a $1000 Walmart gift card! Click here to claim",
                        "Hi John, are we still meeting for lunch tomorrow at 1 PM?",
                        "URGENT! Your bank account has been compromised. Click to secure",
                        "Meeting rescheduled to 3 PM. Please confirm.",
                        "Congratulations! You've won a free iPhone! Claim now",
                        "Reminder: Doctor's appointment tomorrow at 10 AM",
                        "Get rich quick! Earn $5000 weekly from home",
                        "Your package has been delivered. Track here",
                        "Limited time offer! 50% off all products",
                        "Thanks for your purchase. Your order #12345 is confirmed"
                    ],
                    'label': ['spam', 'ham', 'spam', 'ham', 'spam', 'ham', 'spam', 'ham', 'spam', 'ham']
                }
                
                df = pd.DataFrame(sample_data)
                X = df['text'].tolist()
                y = df['label'].tolist()
                
                self.train(X, y)
                print("Local model trained successfully with sample data!")
                
            except Exception as e:
                print(f"Error training model: {e}")
                # Create a simple fallback model
                self.train(["spam", "ham"], ["spam", "ham"])


class IBMGraniteModel:
    def __init__(self, api_key, url, project_id, model_id):
        self.api_key = api_key
        self.url = url
        self.project_id = project_id
        self.model_id = model_id
        
    def predict(self, text):
        """Predict using IBM Granite model"""
        # This is a placeholder for IBM Granite API integration
        # You would need to implement the actual API call based on IBM's documentation
        
        # For demonstration, we'll use a mock response
        # In reality, you would use:
        # from ibm_watson_machine_learning import APIClient
        # client = APIClient(api_key=self.api_key, url=self.url)
        # prediction = client.deployments.score(self.model_id, {'input_text': text})
        
        # Mock response for demonstration
        import random
        
        # Simple heuristic for demo purposes
        spam_keywords = ['win', 'winner', 'prize', 'free', 'cash', 'urgent', 'click', 'congratulations', 'limited']
        text_lower = text.lower()
        
        is_spam = any(keyword in text_lower for keyword in spam_keywords)
        
        if is_spam:
            mock_prediction = 'spam'
            mock_confidence = random.uniform(0.7, 0.99)
        else:
            mock_prediction = 'ham'
            mock_confidence = random.uniform(0.6, 0.95)
        
        return mock_prediction, mock_confidence