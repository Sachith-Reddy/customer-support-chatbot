import pandas as pd
import json
from typing import List, Dict
import re
from collections import Counter

class DatasetProcessor:
    """Process and analyze customer support datasets"""
    
    def __init__(self, csv_path: str):
        self.df = None
        self.csv_path = csv_path
        self.load_data()
    
    def load_data(self):
        """Load customer support data from CSV"""
        try:
            self.df = pd.read_csv(self.csv_path)
            print(f"✅ Loaded {len(self.df)} conversations")
            print(f"📊 Columns: {', '.join(self.df.columns)}")
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            self.df = pd.DataFrame()
    
    def explore_data(self) -> Dict:
        """Get data exploration statistics"""
        if self.df.empty:
            return {}
        
        stats = {
            'total_rows': len(self.df),
            'columns': list(self.df.columns),
            'sample_data': self.df.head(3).to_dict('records'),
            'missing_values': self.df.isnull().sum().to_dict()
        }
        
        return stats
    
    def extract_intents_from_data(self, text_column: str, limit: int = 1000) -> Dict:
        """Extract common patterns and intents from conversations"""
        if self.df.empty or text_column not in self.df.columns:
            return {}
        
        # Get sample of conversations
        texts = self.df[text_column].dropna().head(limit).tolist()
        
        # Common customer support keywords
        intent_keywords = {
            'order_tracking': ['track', 'order', 'shipment', 'delivery', 'where is'],
            'refund': ['refund', 'return', 'money back', 'cancel'],
            'account': ['password', 'login', 'account', 'access'],
            'billing': ['charge', 'bill', 'payment', 'invoice'],
            'product': ['product', 'item', 'price', 'available'],
            'shipping': ['shipping', 'delivery', 'ship', 'arrive'],
            'complaint': ['complaint', 'unhappy', 'terrible', 'worst']
        }
        
        intent_counts = {intent: 0 for intent in intent_keywords}
        
        for text in texts:
            text_lower = str(text).lower()
            for intent, keywords in intent_keywords.items():
                if any(keyword in text_lower for keyword in keywords):
                    intent_counts[intent] += 1
        
        return intent_counts
    
    def extract_common_questions(self, text_column: str, top_n: int = 20) -> List[str]:
        """Extract most common question patterns"""
        if self.df.empty or text_column not in self.df.columns:
            return []
        
        # Filter for questions (contain ?)
        questions = self.df[self.df[text_column].str.contains(r'\?', na=False)][text_column]
        
        # Clean and count
        question_list = questions.str.lower().str.strip().tolist()
        question_counts = Counter(question_list)
        
        # Get top N
        common_questions = [q for q, count in question_counts.most_common(top_n)]
        
        return common_questions
    
    def generate_training_faqs(self, text_column: str, response_column: str = None, limit: int = 50) -> List[Dict]:
        """Generate FAQ entries from dataset"""
        if self.df.empty:
            return []
        
        faqs = []
        
        # If response column exists, create Q&A pairs
        if response_column and response_column in self.df.columns:
            df_subset = self.df[[text_column, response_column]].dropna().head(limit)
            
            for idx, row in df_subset.iterrows():
                question = str(row[text_column]).strip()
                answer = str(row[response_column]).strip()
                
                # Filter out very short or very long entries
                if 10 < len(question) < 200 and 10 < len(answer) < 500:
                    faqs.append({
                        'question': question,
                        'answer': answer,
                        'category': self._classify_category(question),
                        'source': 'kaggle_dataset'
                    })
        else:
            # Just extract questions
            questions = self.df[text_column].dropna().head(limit).tolist()
            
            for question in questions:
                question = str(question).strip()
                if 10 < len(question) < 200 and '?' in question:
                    faqs.append({
                        'question': question,
                        'answer': 'Please contact support for assistance with this inquiry.',
                        'category': self._classify_category(question),
                        'source': 'kaggle_dataset'
                    })
        
        return faqs
    
    def _classify_category(self, text: str) -> str:
        """Classify text into category"""
        text_lower = text.lower()
        
        categories = {
            'orders': ['order', 'track', 'shipment', 'delivery'],
            'refunds': ['refund', 'return', 'money back'],
            'account': ['password', 'login', 'account'],
            'billing': ['bill', 'charge', 'payment'],
            'shipping': ['ship', 'delivery', 'arrive'],
            'general': []
        }
        
        for category, keywords in categories.items():
            if any(keyword in text_lower for keyword in keywords):
                return category
        
        return 'general'
    
    def save_faqs_to_json(self, faqs: List[Dict], output_path: str = 'data/kaggle_faqs.json'):
        """Save generated FAQs to JSON file"""
        try:
            with open(output_path, 'w') as f:
                json.dump({'faqs': faqs}, f, indent=2)
            print(f"✅ Saved {len(faqs)} FAQs to {output_path}")
            return True
        except Exception as e:
            print(f"❌ Error saving FAQs: {e}")
            return False
    
    def merge_with_existing_faqs(self, existing_faq_path: str, new_faqs: List[Dict]) -> List[Dict]:
        """Merge new FAQs with existing ones"""
        try:
            with open(existing_faq_path, 'r') as f:
                existing_data = json.load(f)
                existing_faqs = existing_data.get('faqs', [])
            
            # Combine and remove duplicates based on question
            all_faqs = existing_faqs + new_faqs
            unique_faqs = []
            seen_questions = set()
            
            for faq in all_faqs:
                q = faq['question'].lower().strip()
                if q not in seen_questions:
                    unique_faqs.append(faq)
                    seen_questions.add(q)
            
            print(f"✅ Merged: {len(existing_faqs)} existing + {len(new_faqs)} new = {len(unique_faqs)} unique FAQs")
            return unique_faqs
            
        except Exception as e:
            print(f"❌ Error merging FAQs: {e}")
            return new_faqs
    
    def analyze_sentiment_distribution(self, text_column: str) -> Dict:
        """Analyze sentiment distribution in dataset"""
        if self.df.empty:
            return {}
        
        positive_words = ['good', 'great', 'excellent', 'happy', 'satisfied', 'love', 'thank']
        negative_words = ['bad', 'terrible', 'awful', 'hate', 'disappointed', 'worst', 'horrible']
        
        sentiments = {'positive': 0, 'negative': 0, 'neutral': 0}
        
        for text in self.df[text_column].dropna().head(1000):
            text_lower = str(text).lower()
            pos_count = sum(1 for word in positive_words if word in text_lower)
            neg_count = sum(1 for word in negative_words if word in text_lower)
            
            if pos_count > neg_count:
                sentiments['positive'] += 1
            elif neg_count > pos_count:
                sentiments['negative'] += 1
            else:
                sentiments['neutral'] += 1
        
        return sentiments
