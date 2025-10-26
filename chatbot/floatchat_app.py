import streamlit as st
from models.final_chat_engine import FinalChatEngine
import re
import json

# Page configuration
st.set_page_config(
    page_title="FloatChat - Ocean AI",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state with FINAL dual-API system
if 'final_chat_engine' not in st.session_state:
    st.session_state.final_chat_engine = FinalChatEngine()
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'chat_id' not in st.session_state:
    import time
    st.session_state.chat_id = int(time.time() * 1000)
if 'chat_counter' not in st.session_state:
    st.session_state.chat_counter = 0
if 'chat_saved' not in st.session_state:
    st.session_state.chat_saved = False
if 'processing_response' not in st.session_state:
    st.session_state.processing_response = False

# Function to start new chat
def new_chat():
    import time
    if st.session_state.messages:
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        
        current_chat_id = st.session_state.chat_id
        already_saved = any(chat['id'] == current_chat_id for chat in st.session_state.chat_history)
        
        if not already_saved:
            conversation_summary = {
                'id': st.session_state.chat_id,
                'messages': st.session_state.messages.copy(),
                'timestamp': st.session_state.get('chat_timestamp', 'Recent'),
                'title': generate_chat_title(st.session_state.messages)
            }
            st.session_state.chat_history.append(conversation_summary)
            
            if len(st.session_state.chat_history) > 20:
                st.session_state.chat_history = st.session_state.chat_history[-20:]
            
            st.toast(f"💾 Conversation saved: '{conversation_summary['title']}'", icon="✅")
    
    st.session_state.messages = []
    st.session_state.chat_id = int(time.time() * 1000) + st.session_state.chat_counter
    st.session_state.chat_counter += 1
    st.session_state.chat_timestamp = "Just now"
    st.session_state.chat_saved = False
    st.session_state.processing_response = False

def generate_chat_title(messages):
    if messages and len(messages) > 0:
        first_message = messages[0]["content"]
        title = first_message[:50] + "..." if len(first_message) > 50 else first_message
        return title
    return "New Conversation"

def load_chat(chat_id):
    if 'chat_history' in st.session_state:
        for chat in st.session_state.chat_history:
            if chat['id'] == chat_id:
                st.session_state.messages = chat['messages'].copy()
                st.session_state.chat_id = chat_id
                st.session_state.chat_saved = True
                st.session_state.processing_response = False
                break

def clear_chat_history():
    if 'chat_history' in st.session_state:
        st.session_state.chat_history = []
    st.session_state.messages = []
    import time
    st.session_state.chat_id = int(time.time() * 1000)
    st.session_state.chat_counter = 0
    st.session_state.processing_response = False

# Professional CSS styling
st.markdown("""
<style>
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stDeployButton {display: none;}
    
    /* Professional gradient background */
    .stApp {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 25%, #667eea 50%, #764ba2 75%, #f093fb 100%);
        background-size: 400% 400%;
        animation: gradientShift 20s ease infinite;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Inter', sans-serif !important;
    }
    
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: rgba(0, 0, 0, 0.15) !important;
        backdrop-filter: blur(25px) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.15) !important;
        box-shadow: 4px 0 20px rgba(0, 0, 0, 0.1) !important;
    }
    
    /* Main layout */
    .main .block-container {
        padding: 16px 24px !important;
        max-width: 980px !important;
        margin: 0 auto !important;
        min-height: 100vh !important;
    }
    
    /* Logo section */
    .logo-section {
        display: flex;
        align-items: center;
        gap: 14px;
        margin-bottom: 24px;
        padding: 20px 16px;
        background: rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(15px);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        transition: all 0.3s ease;
    }
    
    .logo-icon {
        width: 44px;
        height: 44px;
        background: linear-gradient(135deg, #667eea, #764ba2);
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 22px;
        color: white;
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
    }
    
    .logo-text {
        font-size: 26px;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea, #f093fb, #4facfe);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -0.8px;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea, #764ba2) !important;
        border: none !important;
        border-radius: 14px !important;
        color: white !important;
        padding: 14px 18px !important;
        font-weight: 600 !important;
        width: 100% !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.3) !important;
        font-size: 15px !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 12px 32px rgba(102, 126, 234, 0.4) !important;
        background: linear-gradient(135deg, #7c8ef0, #8a5bb8) !important;
    }
    
    /* Welcome screen */
    .welcome-title {
        font-size: 40px;
        font-weight: 600;
        margin-bottom: 16px;
        background: linear-gradient(135deg, #667eea, #f093fb, #4facfe, #f5576c);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-size: 300% 300%;
        animation: gradientText 4s ease infinite;
        letter-spacing: -1px;
        line-height: 1.1;
    }
    
    @keyframes gradientText {
        0%, 100% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
    }
    
    .welcome-subtitle {
        font-size: 18px;
        color: rgba(255, 255, 255, 0.8);
        margin: 0 0 20px 0;
        max-width: 650px;
        line-height: 1.7;
        font-weight: 400;
    }
    
    .feature-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
        gap: 18px;
        margin-top: 40px;
        width: 100%;
        max-width: 800px;
    }
    
    .feature-item {
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(15px);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 16px;
        padding: 20px 16px;
        text-align: center;
        transition: all 0.3s ease;
        cursor: pointer;
        min-height: 120px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    
    .feature-item:hover {
        background: rgba(255, 255, 255, 0.12);
        transform: translateY(-4px);
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.2);
        border-color: rgba(255, 255, 255, 0.25);
    }
    
    .feature-icon {
        font-size: 28px;
        margin-bottom: 12px;
    }
    
    .feature-title {
        font-size: 16px;
        font-weight: 600;
        color: white;
        margin-bottom: 8px;
    }
    
    .feature-desc {
        font-size: 14px;
        color: rgba(255, 255, 255, 0.7);
        line-height: 1.4;
    }
    
    /* Message styling */
    .message {
        display: flex;
        align-items: flex-start;
        gap: 16px;
        max-width: 85%;
        margin-bottom: 28px;
        animation: messageSlideIn 0.4s ease;
    }
    
    .user-message {
        align-self: flex-end;
        flex-direction: row-reverse;
    }
    
    .ai-message {
        align-self: flex-start;
    }
    
    .message-avatar {
        width: 42px;
        height: 42px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 18px;
        flex-shrink: 0;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25);
    }
    
    .user-avatar {
        background: linear-gradient(135deg, #667eea, #764ba2);
        border: 2px solid rgba(255, 255, 255, 0.2);
    }
    
    .ai-avatar {
        background: linear-gradient(135deg, #f093fb, #f5576c);
        border: 2px solid rgba(255, 255, 255, 0.2);
    }
    
    .message-content {
        padding: 20px 24px;
        border-radius: 20px;
        line-height: 1.7;
        font-size: 16px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
        backdrop-filter: blur(15px);
        word-wrap: break-word;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .user-message .message-content {
        background: rgba(102, 126, 234, 0.2);
        border: 1px solid rgba(102, 126, 234, 0.3);
        color: white;
        border-radius: 20px 20px 6px 20px;
    }
    
    .ai-message .message-content {
        background: rgba(255, 255, 255, 0.12);
        border: 1px solid rgba(255, 255, 255, 0.2);
        color: white;
        border-radius: 20px 20px 20px 6px;
    }
    
    /* Input styling */
    .stTextInput > div > div > input {
        background: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 20px !important;
        color: white !important;
        padding: 16px 24px !important;
        font-size: 16px !important;
        backdrop-filter: blur(15px) !important;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: rgba(255, 255, 255, 0.6) !important;
    }
    
    @keyframes messageSlideIn {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
</style>

<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    # Logo section
    st.markdown("""
    <div class="logo-section">
        <div class="logo-icon">
            <i class="fas fa-water"></i>
        </div>
        <div class="logo-text">FloatChat</div>
    </div>
    """, unsafe_allow_html=True)
    
    # New chat button
    if st.button("🆕 New Conversation", key="new_chat", help="Start a new conversation"):
        new_chat()
        st.rerun()
    
    st.markdown("---")
    
    # Chat history
    if 'chat_history' in st.session_state and st.session_state.chat_history:
        st.markdown("### Recent Conversations")
        
        recent_chats = st.session_state.chat_history[-5:]
        for i, chat in enumerate(reversed(recent_chats)):
            unique_key = f"load_chat_{chat['id']}_{i}_{st.session_state.chat_counter}"
            display_title = chat['title'][:40] + "..." if len(chat['title']) > 40 else chat['title']
            
            if st.button(
                f"💬 {display_title}", 
                key=unique_key, 
                help=f"Load conversation: '{chat['title']}'"
            ):
                load_chat(chat['id'])
                st.toast(f"📂 Loaded conversation: '{chat['title']}'", icon="✅")
                st.rerun()
        
        st.markdown("---")
        if st.button("🗑️ Clear History", key="clear_history", help="Clear all conversation history"):
            clear_chat_history()
            st.rerun()
    else:
        st.markdown("### Recent Conversations")
        st.markdown("*No previous conversations yet.*")

# Main content area
if not st.session_state.messages:
    # Welcome screen
    conversation_count = len(st.session_state.get('chat_history', []))
    welcome_message = "Welcome back to FloatChat" if conversation_count > 0 else "Welcome to FloatChat"
    
    st.markdown(f"""
    <div style="text-align: left; padding: 20px 0;">
        <h1 class="welcome-title">{welcome_message}</h1>
        <p class="welcome-subtitle">
            Access real-time ocean data from the global ARGO float network with AI-powered analysis. 
            Get instant insights on temperature, salinity, and marine conditions worldwide.
            <br><small style='color: rgba(102, 255, 102, 0.8); font-size: 14px; font-weight: 600;'>🟢 Live Argovis API + Mistral AI</small>
        </p>
        
        <div class="feature-grid">
            <div class="feature-item">
                <div class="feature-icon">🌊</div>
                <div class="feature-title">Live Ocean Data</div>
                <div class="feature-desc">Real-time ARGO float network with global coverage</div>
            </div>
            <div class="feature-item">
                <div class="feature-icon">🛰️</div>
                <div class="feature-title">Argovis Integration</div>
                <div class="feature-desc">Direct access to massive oceanographic database</div>
            </div>
            <div class="feature-item">
                <div class="feature-icon">🧠</div>
                <div class="feature-title">AI Analysis</div>
                <div class="feature-desc">Intelligent insights with conversation memory</div>
            </div>
            <div class="feature-item">
                <div class="feature-icon">📍</div>
                <div class="feature-title">Location-Based</div>
                <div class="feature-desc">Query specific coordinates and regions</div>
            </div>
            <div class="feature-item">
                <div class="feature-icon">📊</div>
                <div class="feature-title">Data Analytics</div>
                <div class="feature-desc">Statistical analysis and trend identification</div>
            </div>
            <div class="feature-item">
                <div class="feature-icon">🌡️</div>
                <div class="feature-title">Multi-Parameter</div>
                <div class="feature-desc">Temperature, salinity, pressure, and more</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
else:
    # Display messages
    for i, message in enumerate(st.session_state.messages):
        if message["role"] == "user":
            st.markdown(f"""
            <div class="message user-message">
                <div class="message-avatar user-avatar">
                    <i class="fas fa-user"></i>
                </div>
                <div class="message-content">{message["content"]}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="message ai-message">
                <div class="message-avatar ai-avatar">
                    <i class="fas fa-water"></i>
                </div>
                <div class="message-content">{message["content"]}</div>
            </div>
            """, unsafe_allow_html=True)

# Input form
with st.form(key="chat_form", clear_on_submit=True):
    col1, col2 = st.columns([6, 1])
    
    with col1:
        user_input = st.text_input(
            "",
            placeholder="Ask about ocean data: 'Temperature in Indian Ocean' or 'Recent ARGO floats'",
            key="user_message",
            label_visibility="collapsed"
        )
    
    with col2:
        send_button = st.form_submit_button("Send", help="Send message")

# Handle message sending
if send_button and user_input.strip():
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    st.session_state.processing_response = False
    st.rerun()

# Process AI response
if (st.session_state.messages and 
    st.session_state.messages[-1]["role"] == "user" and 
    not st.session_state.processing_response):
    
    st.session_state.processing_response = True
    
    with st.spinner("🤖 FloatChat is analyzing ocean data..."):
        try:
            # Build conversation context
            conversation_context = ""
            recent_messages = st.session_state.messages[-10:] if len(st.session_state.messages) > 10 else st.session_state.messages
            
            for msg in recent_messages[:-1]:
                if msg["role"] == "user":
                    conversation_context += f"User: {msg['content']}\n"
                else:
                    conversation_context += f"Assistant: {msg['content']}\n"
            
            current_query = st.session_state.messages[-1]["content"]
            
            # Use FinalChatEngine for dual-API processing
            response = st.session_state.final_chat_engine.process_query(current_query, conversation_context)
            ai_response = response.get('text', 'I can help you explore live ARGO ocean data with AI-powered insights!')
            
        except Exception as e:
            ai_response = f"""🌊 **FloatChat - Live Ocean Data Explorer**

I'm your AI assistant for exploring real-time ocean data from the ARGO float network!

**Available Data:**
- Live temperature and salinity measurements
- Global ocean coverage via Argovis API
- Real-time platform tracking
- Geographic and temporal analysis

**Try asking:**
- "Show me temperature data from the Indian Ocean"
- "What's the salinity near coordinates 15°N, 68°E?"
- "Recent ARGO float measurements"
- "Ocean conditions in the Arabian Sea"

Ready to help you explore the oceans! (Error: {str(e)})"""
    
    # Add AI response
    st.session_state.messages.append({"role": "assistant", "content": ai_response})
    st.session_state.processing_response = False
    st.rerun()

elif st.session_state.processing_response:
    st.session_state.processing_response = False