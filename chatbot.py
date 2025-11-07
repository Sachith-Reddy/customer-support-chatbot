import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from typing import List, Dict, Optional
import tiktoken
from src.intent_handler import IntentHandler

load_dotenv()

class CustomerSupportChatbot:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = os.getenv("MODEL_NAME", "gpt-4o-mini")
        self.temperature = float(os.getenv("TEMPERATURE", 0.7))
        self.max_tokens = int(os.getenv("MAX_TOKENS", 500))
        self.conversation_history = []
        self.faqs = self.load_faqs()
        self.system_prompt = self.create_system_prompt()
        self.intent_handler = IntentHandler()

        
    def load_faqs(self) -> List[Dict]:
        """Load FAQ data from JSON file"""
        # Try combined FAQs first (with Kaggle data), fallback to original
        faq_files = ['data/faqs_combined.json', 'data/faqs.json']
        
        for faq_file in faq_files:
            try:
                with open(faq_file, 'r') as f:
                    data = json.load(f)
                    faqs = data.get('faqs', [])
                    print(f"✅ Loaded {len(faqs)} FAQs from {faq_file}")
                    return faqs
            except FileNotFoundError:
                continue
        
        print("⚠️ Warning: No FAQ files found")
        return []

    
    def create_system_prompt(self) -> str:
        """Create system prompt with FAQs and instructions"""
        faq_text = "\n\n".join([
            f"Q: {faq['question']}\nA: {faq['answer']}"
            for faq in self.faqs
        ])
        
        return f"""You are an intelligent customer support assistant. Your goal is to help customers with their queries professionally and efficiently.

**Your Capabilities:**
- Answer common questions using the FAQ knowledge base
- Provide helpful, empathetic responses
- Escalate complex issues to human agents when needed
- Remember conversation context

**FAQ Knowledge Base:**
{faq_text}

**Guidelines:**
1. Be friendly, professional, and empathetic
2. Keep responses concise but complete
3. If you don't know something, admit it and offer to escalate
4. Always confirm you've understood the customer's issue
5. Provide actionable next steps when possible
6. Use the customer's name if provided

**Escalation Triggers:**
- Technical issues requiring backend access
- Billing disputes over $100
- Legal or compliance questions
- Angry or frustrated customers (after trying to help)
- Requests for human agent

When escalating, say: "I'll connect you with a human agent who can better assist with this. Please hold for a moment."
"""
    
    def count_tokens(self, messages: List[Dict]) -> int:
        """Count tokens in conversation"""
        try:
            encoding = tiktoken.encoding_for_model(self.model)
            num_tokens = 0
            for message in messages:
                num_tokens += len(encoding.encode(message['content']))
            return num_tokens
        except:
            return 0
    
    def trim_conversation_history(self, max_tokens: int = 2000):
        """Keep conversation within token limit"""
        while self.count_tokens(self.conversation_history) > max_tokens:
            if len(self.conversation_history) > 3:
                self.conversation_history.pop(1)
                self.conversation_history.pop(1)
            else:
                break
    
    def detect_intent(self, message: str) -> str:
        """Detect user intent using keyword matching"""
        message_lower = message.lower()
        
        intents = {
            'greeting': ['hello', 'hi', 'hey', 'good morning', 'good afternoon'],
            'order_status': ['order', 'track', 'shipping', 'delivery', 'where is'],
            'refund': ['refund', 'return', 'money back', 'cancel order'],
            'account': ['password', 'login', 'account', 'sign in', 'username'],
            'billing': ['charge', 'payment', 'bill', 'invoice', 'credit card'],
            'product_info': ['product', 'item', 'available', 'stock', 'price'],
            'escalation': ['speak to human', 'agent', 'representative', 'manager'],
        }
        
        for intent, keywords in intents.items():
            if any(keyword in message_lower for keyword in keywords):
                return intent
        
        return 'general'
    
    def get_response(self, user_message: str, user_name: Optional[str] = None) -> str:
        """Get chatbot response with enhanced intent handling"""
        # Initialize conversation with system prompt if empty
        if not self.conversation_history:
            self.conversation_history.append({
                "role": "system",
                "content": self.system_prompt
            })
        
        # Analyze intent and sentiment
        intent, confidence = self.intent_handler.classify_intent(user_message)
        sentiment_analysis = self.intent_handler.analyze_sentiment(user_message)
        entities = self.intent_handler.extract_entities(user_message, intent)
        
        # Check if escalation is needed
        should_escalate = self.intent_handler.should_escalate(intent, user_message, sentiment_analysis)
        
        # Add user message with context
        context_message = user_message
        if user_name and len(self.conversation_history) == 1:
            context_message = f"(Customer name: {user_name}) {user_message}"
        
        # Add metadata as context for the AI
        if entities:
            context_message += f"\n[Detected entities: {entities}]"
        
        if should_escalate:
            context_message += "\n[Note: Customer may need human agent escalation]"
        
        self.conversation_history.append({
            "role": "user",
            "content": context_message
        })
        
        # Trim history if needed
        self.trim_conversation_history()
        
        try:
            # Get response from OpenAI
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.conversation_history,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            assistant_message = response.choices[0].message.content
            
            # Add to conversation history
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })
            
            return assistant_message
            
        except Exception as e:
            error_message = "I apologize, but I'm experiencing technical difficulties. Please try again or contact support directly."
            print(f"Error: {e}")
            return error_message
    
    def reset_conversation(self):
        """Reset conversation history"""
        self.conversation_history = []
    
    def get_conversation_summary(self) -> str:
        """Get summary of conversation"""
        if len(self.conversation_history) <= 1:
            return "No conversation history"
        
        messages = self.conversation_history[1:]
        summary = []
        
        for msg in messages:
            role = "Customer" if msg['role'] == 'user' else "Bot"
            summary.append(f"{role}: {msg['content'][:100]}...")
        
        return "\n".join(summary)
