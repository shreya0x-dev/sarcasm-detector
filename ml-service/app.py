"""
app.py - Lightweight Sarcasm Detection ML Service
Uses TF-IDF + Logistic Regression for fast, accurate predictions
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import re
import pickle
import numpy as np
import os
import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

app = Flask(__name__)
CORS(app)

class SarcasmDetector:
    def __init__(self):
        self.vectorizer = None
        self.model = None
        self.load_or_train_model()
    
    def preprocess_text(self, text):
        """Clean and normalize text"""
        text = text.lower()
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text)
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Keep only alphanumeric and basic punctuation
        text = re.sub(r'[^\w\s!?.;,\']', '', text)
        return text.strip()
    
    def extract_features(self, text):
        """Extract linguistic features for sarcasm detection"""
        features = {}
        
        # Punctuation features
        features['exclamation_count'] = text.count('!')
        features['question_count'] = text.count('?')
        features['ellipsis'] = 1 if '...' in text else 0
        features['caps_ratio'] = sum(1 for c in text if c.isupper()) / max(len(text), 1)
        
        # Sarcasm indicator words
        sarcasm_words = [
            'yeah', 'right', 'sure', 'great', 'wonderful', 
            'perfect', 'brilliant', 'fantastic', 'obviously', 
            'totally', 'real', 'nice', 'wow', 'thanks',
            'super', 'amazing', 'lovely', 'splendid'
        ]
        features['sarcasm_words'] = sum(1 for word in sarcasm_words if word in text.lower())
        
        # Intensifiers
        intensifiers = ['so', 'very', 'really', 'absolutely', 'definitely']
        features['intensifiers'] = sum(1 for word in intensifiers if word in text.lower())
        
        return features
    
    def load_or_train_model(self):
        """Load pre-trained model or train a new one"""
        model_path = 'sarcasm_model.pkl'
        vectorizer_path = 'vectorizer.pkl'
        
        if os.path.exists(model_path) and os.path.exists(vectorizer_path):
            try:
                with open(model_path, 'rb') as f:
                    self.model = pickle.load(f)
                with open(vectorizer_path, 'rb') as f:
                    self.vectorizer = pickle.load(f)
                print(" Loaded pre-trained model")
            except Exception as e:
                print(f"⚠ Error loading model: {e}")
                print("Training new model...")
                self.train_model()
        else:
            print("⚠ No pre-trained model found")
            self.train_model()
    
    def train_model(self):
        """Train model with dataset"""
        dataset_path = 'Sarcasm_Headlines_Dataset.json'
        
        # Check if dataset exists
        if os.path.exists(dataset_path):
            print(f" Loading dataset from {dataset_path}...")
            try:
                with open(dataset_path, 'r', encoding='utf-8') as f:
                    data = [json.loads(line) for line in f]
                
                X = [item['headline'] for item in data]
                y = [item['is_sarcastic'] for item in data]
                
                print(f" Loaded {len(X)} samples from dataset")
                
                # Split data
                X_train, X_test, y_train, y_test = train_test_split(
                    X, y, test_size=0.2, random_state=42, stratify=y
                )
                
                # Train
                print("Training model on real dataset...")
                self.vectorizer = TfidfVectorizer(
                    max_features=1000,
                    ngram_range=(1, 3),
                    min_df=5,
                    max_df=0.8
                )
                
                X_train_vec = self.vectorizer.fit_transform(X_train)
                
                self.model = LogisticRegression(
                    random_state=42,
                    max_iter=1000,
                    C=1.0,
                    class_weight='balanced'
                )
                self.model.fit(X_train_vec, y_train)
                
                # Evaluate
                X_test_vec = self.vectorizer.transform(X_test)
                accuracy = self.model.score(X_test_vec, y_test)
                print(f"✓ Model accuracy on test set: {accuracy:.2%}")
                
                # Save model
                with open('sarcasm_model.pkl', 'wb') as f:
                    pickle.dump(self.model, f)
                with open('vectorizer.pkl', 'wb') as f:
                    pickle.dump(self.vectorizer, f)
                
                print("✓ Model trained and saved successfully!")
                return
                
            except Exception as e:
                print(f"⚠ Error loading dataset: {e}")
                print("Falling back to sample data...")
        
        # Fallback: Train with sample data
        print("Training with sample data...")
        self.train_with_sample_data()
    
    def train_with_sample_data(self):
        """Train with small sample dataset (fallback)"""
        sarcastic_samples = [
            "Oh great, another meeting that could have been an email",
            "Yeah right, like that's gonna happen",
            "Sure, because that makes total sense",
            "Wow, what a brilliant idea",
            "Oh perfect, just what I needed today",
            "Fantastic, another email to ignore",
            "Oh wonderful, more work on Friday",
            "Real nice of you to tell me now",
            "Obviously, because I have nothing better to do",
            "Yeah, totally what I wanted to hear",
            "Oh sure, take your time",
            "Great, just great",
            "Wonderful news, really",
            "So glad you asked",
            "Perfect timing as always"
        ]
        
        normal_samples = [
            "I'm really excited about this project",
            "That was a very helpful meeting",
            "Thank you so much for your assistance",
            "I genuinely appreciate your help",
            "This is actually quite interesting",
            "I'm looking forward to working with you",
            "Great work on the presentation today",
            "That's a really good point",
            "I completely agree with your suggestion",
            "This information is very useful",
            "I'm happy to help with this",
            "That sounds like a good plan",
            "I understand your concern",
            "Thank you for the update",
            "I appreciate you taking the time"
        ]
        
        X = sarcastic_samples + normal_samples
        y = [1] * len(sarcastic_samples) + [0] * len(normal_samples)
        
        print(f"Training with {len(X)} sample sentences...")
        
        # Train vectorizer and model
        self.vectorizer = TfidfVectorizer(max_features=500, ngram_range=(1, 2))
        X_vectorized = self.vectorizer.fit_transform(X)
        
        self.model = LogisticRegression(random_state=42, max_iter=1000)
        self.model.fit(X_vectorized, y)
        
        # Save model
        with open('sarcasm_model.pkl', 'wb') as f:
            pickle.dump(self.model, f)
        with open('vectorizer.pkl', 'wb') as f:
            pickle.dump(self.vectorizer, f)
        
        print("Sample model trained and saved")
        print("For better accuracy, download Sarcasm_Headlines_Dataset.json")
    
    def predict(self, text):
        """Predict if text is sarcastic"""
        if not text or len(text.strip()) == 0:
            return {
                'is_sarcastic': False,
                'confidence': 0.0,
                'explanation': 'Empty text provided'
            }
        
        cleaned_text = self.preprocess_text(text)
        
        # Get TF-IDF features
        X = self.vectorizer.transform([cleaned_text])
        
        # Get prediction and probability
        prediction = self.model.predict(X)[0]
        probability = self.model.predict_proba(X)[0]
        
        # Extract linguistic features for boosting
        features = self.extract_features(text)
        boost = 0
        
        # Boost confidence based on linguistic features
        if features['sarcasm_words'] >= 2:
            boost += 0.15
        elif features['sarcasm_words'] >= 1:
            boost += 0.08
        
        if features['exclamation_count'] >= 2:
            boost += 0.1
        elif features['exclamation_count'] >= 1:
            boost += 0.05
        
        if features['ellipsis']:
            boost += 0.08
        
        if features['intensifiers'] >= 2:
            boost += 0.07
        
        # Adjust confidence with feature boost
        base_confidence = probability[1]
        confidence = min(base_confidence + boost, 0.98)
        
        # Final decision
        is_sarcastic = confidence > 0.5
        
        return {
            'is_sarcastic': bool(is_sarcastic),
            'confidence': float(confidence),
            'explanation': self.generate_explanation(is_sarcastic, features, base_confidence)
        }
    
    def generate_explanation(self, is_sarcastic, features, base_confidence):
        """Generate human-readable explanation"""
        if is_sarcastic:
            reasons = []
            
            if features['sarcasm_words'] > 0:
                reasons.append("ironic language patterns")
            if features['exclamation_count'] > 0:
                reasons.append("emphatic punctuation")
            if features['ellipsis']:
                reasons.append("trailing ellipsis suggesting tone")
            if features['intensifiers'] > 0:
                reasons.append("exaggerated intensifiers")
            
            if reasons:
                return f"Detected sarcastic tone with {', '.join(reasons)}"
            return "Detected sarcastic tone based on linguistic patterns"
        else:
            if base_confidence < 0.3:
                return "Text appears to be genuine and straightforward"
            else:
                return "Text likely genuine, though some ambiguous elements present"

# Initialize detector
print("=" * 60)
print(" Initializing Sarcasm Detection ML Service")
print("=" * 60)
detector = SarcasmDetector()
print("=" * 60)

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'message': 'Python ML service is running',
        'model_loaded': detector.model is not None
    })

@app.route('/predict', methods=['POST'])
def predict():
    """Sarcasm prediction endpoint"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({'error': 'Text is required'}), 400
        
        text = data['text']
        
        if not text.strip():
            return jsonify({'error': 'Text cannot be empty'}), 400
        
        if len(text) > 5000:
            return jsonify({'error': 'Text is too long (max 5000 characters)'}), 400
        
        # Get prediction
        result = detector.predict(text)
        
        return jsonify(result)
    
    except Exception as e:
        print(f"Error in prediction: {str(e)}")
        return jsonify({
            'error': 'Prediction failed',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    print("\n ML Service ready for predictions!")
    print(" Listening on http://localhost:5000")
    print("=" * 60 + "\n")
    app.run(host='0.0.0.0', port=5000, debug=True)