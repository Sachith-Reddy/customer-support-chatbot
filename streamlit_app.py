import streamlit as st
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.chatbot import CustomerSupportChatbot
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Customer Support Chatbot",
    page_icon="🤖",
    layout="centered"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .user-message {
        background-color: #e3f2fd;
        text-align: right;
    }
    .bot-message {
        background-color: #f5f5f5;
    }
    .message-time {
        font-size: 0.75rem;
        color: #666;
        margin-top: 0.25rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'chatbot' not in st.session_state:
    st.session_state.chatbot = CustomerSupportChatbot()
    st.session_state.messages = []
    st.session_state.user_name = None

# Header
st.markdown('<div class="main-header">🤖 Customer Support Assistant</div>', unsafe_allow_html=True)
st.markdown("---")

# Sidebar
with st.sidebar:
    st.header("💬 Chat Settings")
    
    # User name input
    user_name = st.text_input("Your Name (Optional)", key="name_input")
    if user_name and not st.session_state.user_name:
        st.session_state.user_name = user_name
        st.success(f"Welcome, {user_name}!")
    
    st.markdown("---")
    
    # Reset conversation
    if st.button("🔄 New Conversation"):
        st.session_state.chatbot.reset_conversation()
        st.session_state.messages = []
        st.session_state.user_name = None
        st.rerun()
    
    st.markdown("---")
    
    # Download conversation
    if st.session_state.messages:
        conversation_text = "\n\n".join([
            f"{'You' if msg['role'] == 'user' else 'Bot'}: {msg['content']}"
            for msg in st.session_state.messages
        ])
        st.download_button(
            label="📥 Download Chat",
            data=conversation_text,
            file_name=f"chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain"
        )
    
    st.markdown("---")
    st.info("💡 **Tip:** I can help with orders, refunds, account issues, and more!")

# Display chat messages
for message in st.session_state.messages:
    role_class = "user-message" if message['role'] == 'user' else "bot-message"
    role_label = "You" if message['role'] == 'user' else "🤖 Support Bot"
    
    st.markdown(f"""
    <div class="chat-message {role_class}">
        <strong>{role_label}</strong>
        <div>{message['content']}</div>
        <div class="message-time">{message['timestamp']}</div>
    </div>
    """, unsafe_allow_html=True)

# Chat input
user_input = st.chat_input("Type your message here...")

if user_input:
    # Add user message
    timestamp = datetime.now().strftime("%I:%M %p")
    st.session_state.messages.append({
        "role": "user",
        "content": user_input,
        "timestamp": timestamp
    })
    
    # Get bot response
    with st.spinner("🤔 Thinking..."):
        bot_response = st.session_state.chatbot.get_response(
            user_input,
            st.session_state.user_name
        )
    
    # Add bot message
    st.session_state.messages.append({
        "role": "assistant",
        "content": bot_response,
        "timestamp": datetime.now().strftime("%I:%M %p")
    })
    
    st.rerun()

# Show quick action buttons if no messages
if not st.session_state.messages:
    st.markdown("### 🚀 Quick Actions")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📦 Track Order"):
            st.session_state.messages.append({
                "role": "user",
                "content": "I want to track my order",
                "timestamp": datetime.now().strftime("%I:%M %p")
            })
            st.rerun()
    
    with col2:
        if st.button("💰 Request Refund"):
            st.session_state.messages.append({
                "role": "user",
                "content": "I need a refund",
                "timestamp": datetime.now().strftime("%I:%M %p")
            })
            st.rerun()
     
    with col3:
        if st.button("🔐 Account Help"):
            st.session_state.messages.append({
                "role": "user",
                "content": "I have an account issue",
                "timestamp": datetime.now().strftime("%I:%M %p")
            })
            st.rerun()
