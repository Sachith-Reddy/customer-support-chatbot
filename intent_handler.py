from typing import Dict, List, Tuple, Optional
import json
import re

class IntentHandler:
    """Advanced intent recognition and entity extraction"""
    
    def __init__(self):
        self.intents = self.load_intent_patterns()
        self.sentiment_words = self.load_sentiment_words()
    
    def load_intent_patterns(self) -> Dict:
        """Load intent patterns and responses"""
        return {
            'greeting': {
                'patterns': ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 'good evening', 'greetings', 'howdy'],
                'responses': [
                    "Hello! How can I help you today?",
                    "Hi there! What can I assist you with?",
                    "Welcome! How may I help you?"
                ]
            },
            'goodbye': {
                'patterns': ['bye', 'goodbye', 'see you', 'thanks bye', 'have a nice day', 'farewell'],
                'responses': [
                    "Thank you for contacting us! Have a great day!",
                    "Goodbye! Feel free to reach out anytime.",
                    "Take care! We're here if you need us."
                ]
            },
            'order_status': {
                'patterns': ['order', 'track', 'shipment', 'delivery', 'package', 'where is my', 'shipped', 'sent'],
                'entities': ['order_number'],
                'responses': [
                    "I can help you track your order. Could you provide your order number?",
                    "Let me check your order status. What's your order number?"
                ]
            },
            'refund_request': {
                'patterns': ['refund', 'return', 'money back', 'cancel order', 'give back'],
                'entities': ['order_number', 'reason'],
                'responses': [
                    "I'll help you with your refund request. May I have your order number?",
                    "I understand you'd like a refund. Let me assist you with that."
                ]
            },
            'account_issue': {
                'patterns': ['password', 'login', 'account locked', 'cant access', 'sign in', 'username', 'forgot'],
                'responses': [
                    "Let me help you with your account issue.",
                    "I can assist with your account access. What seems to be the problem?"
                ]
            },
            'product_inquiry': {
                'patterns': ['product', 'available', 'in stock', 'price', 'cost', 'how much', 'item', 'details'],
                'entities': ['product_name'],
                'responses': [
                    "I can help you with product information. What product are you interested in?",
                    "What product would you like to know more about?"
                ]
            },
            'billing_issue': {
                'patterns': ['charged', 'billing', 'payment', 'invoice', 'receipt', 'transaction', 'money'],
                'entities': ['amount', 'date'],
                'responses': [
                    "Let me look into your billing concern.",
                    "I'll help resolve this billing issue. Can you provide more details?"
                ]
            },
            'shipping_inquiry': {
                'patterns': ['shipping', 'delivery time', 'how long', 'when will', 'arrive', 'get it'],
                'responses': [
                    "I can provide shipping information. What would you like to know?",
                    "Let me help with your shipping question."
                ]
            },
            'complaint': {
                'patterns': ['complaint', 'unhappy', 'disappointed', 'terrible', 'horrible', 'worst', 'angry', 'frustrated'],
                'escalate': True,
                'responses': [
                    "I'm sorry to hear about your experience. Let me help resolve this.",
                    "I apologize for the inconvenience. I'm here to help make this right."
                ]
            },
            'positive_feedback': {
                'patterns': ['thanks', 'thank you', 'appreciate', 'great', 'excellent', 'perfect', 'awesome'],
                'responses': [
                    "You're very welcome! Is there anything else I can help you with?",
                    "I'm glad I could help! Feel free to reach out anytime."
                ]
            }
        }
    
    def load_sentiment_words(self) -> Dict:
        """Load sentiment analysis words"""
        return {
            'positive': ['good', 'great', 'excellent', 'happy', 'satisfied', 'love', 'perfect', 'amazing', 'wonderful', 'fantastic'],
            'negative': ['bad', 'terrible', 'awful', 'hate', 'disappointed', 'worst', 'horrible', 'angry', 'frustrated', 'upset'],
            'urgent': ['urgent', 'asap', 'immediately', 'now', 'emergency', 'critical', 'important']
        }
    
    def extract_entities(self, message: str, intent: str) -> Dict:
        """Extract entities from message"""
        entities = {}
        message_lower = message.lower()
        
        # Order number pattern (various formats)
        order_patterns = [
            r'#?(\d{6,10})',           # #123456 or 123456
            r'ORD[- ]?(\d{6,10})',     # ORD-123456
            r'order[- ]?(\d{6,10})'    # order 123456
        ]
        
        for pattern in order_patterns:
            match = re.search(pattern, message, re.IGNORECASE)
            if match:
                entities['order_number'] = match.group(1) if len(match.groups()) > 0 else match.group(0)
                break
        
        # Email pattern
        email_pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
        email_match = re.search(email_pattern, message)
        if email_match:
            entities['email'] = email_match.group(0)
        
        # Amount pattern
        amount_patterns = [
            r'\$(\d+(?:\.\d{2})?)',    # $50.00
            r'(\d+(?:\.\d{2})?)\s*(?:dollars|usd|bucks)'  # 50 dollars
        ]
        
        for pattern in amount_patterns:
            match = re.search(pattern, message, re.IGNORECASE)
            if match:
                entities['amount'] = match.group(1)
                break
        
        # Date pattern
        date_patterns = [
            r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',  # 12/31/2024
            r'(january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{1,2}'
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, message, re.IGNORECASE)
            if match:
                entities['date'] = match.group(0)
                break
        
        # Phone number pattern
        phone_pattern = r'(\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        phone_match = re.search(phone_pattern, message)
        if phone_match:
            entities['phone'] = phone_match.group(0)
        
        return entities
    
    def classify_intent(self, message: str) -> Tuple[str, float]:
        """Classify intent with confidence score"""
        message_lower = message.lower()
        best_match = ('general', 0.0)
        
        for intent_name, intent_data in self.intents.items():
            patterns = intent_data.get('patterns', [])
            matches = sum(1 for pattern in patterns if pattern in message_lower)
            
            if matches > 0:
                # Calculate confidence based on match ratio
                confidence = min(matches / len(patterns) + 0.3, 1.0)
                if confidence > best_match[1]:
                    best_match = (intent_name, confidence)
        
        return best_match
    
    def analyze_sentiment(self, message: str) -> Dict:
        """Analyze sentiment and urgency"""
        message_lower = message.lower()
        
        positive_count = sum(1 for word in self.sentiment_words['positive'] if word in message_lower)
        negative_count = sum(1 for word in self.sentiment_words['negative'] if word in message_lower)
        urgent_count = sum(1 for word in self.sentiment_words['urgent'] if word in message_lower)
        
        # Determine overall sentiment
        if negative_count > positive_count:
            sentiment = 'negative'
        elif positive_count > negative_count:
            sentiment = 'positive'
        else:
            sentiment = 'neutral'
        
        # Check for urgency
        is_urgent = urgent_count > 0 or '!!!' in message or '???' in message
        
        # Check for frustration indicators
        has_caps = sum(1 for c in message if c.isupper()) > len(message) * 0.5
        has_multiple_punctuation = '!!' in message or '??' in message
        
        return {
            'sentiment': sentiment,
            'urgency': 'high' if is_urgent else 'normal',
            'frustration_level': 'high' if (has_caps or has_multiple_punctuation) else 'low',
            'positive_score': positive_count,
            'negative_score': negative_count
        }
    
    def should_escalate(self, intent: str, message: str, sentiment: Dict) -> bool:
        """Determine if conversation should be escalated to human"""
        escalation_keywords = ['speak to human', 'manager', 'representative', 'real person', 'human agent']
        
        # Direct escalation request
        if any(keyword in message.lower() for keyword in escalation_keywords):
            return True
        
        # Intent marked for escalation
        intent_data = self.intents.get(intent, {})
        if intent_data.get('escalate', False):
            return True
        
        # Negative sentiment with high frustration
        if sentiment['sentiment'] == 'negative' and sentiment['frustration_level'] == 'high':
            return True
        
        # High urgency with negative sentiment
        if sentiment['urgency'] == 'high' and sentiment['sentiment'] == 'negative':
            return True
        
        return False
    
    def get_suggested_response(self, intent: str) -> Optional[str]:
        """Get a suggested response template for the intent"""
        intent_data = self.intents.get(intent, {})
        responses = intent_data.get('responses', [])
        
        if responses:
            import random
            return random.choice(responses)
        
        return None
