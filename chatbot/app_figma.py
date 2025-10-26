import streamlit as st
from models.final_chat_engine import FinalChatEngine
import re
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

# Optional imports for additional plotting capabilities
try:
    import matplotlib.pyplot as plt
    import seaborn as sns
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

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
if 'last_ocean_response' not in st.session_state:
    st.session_state.last_ocean_response = None
if 'last_user_query' not in st.session_state:
    st.session_state.last_user_query = ""
if 'chat_id' not in st.session_state:
    import time
    st.session_state.chat_id = int(time.time() * 1000)  # Use timestamp for unique IDs
if 'chat_counter' not in st.session_state:
    st.session_state.chat_counter = 0
if 'chat_saved' not in st.session_state:
    st.session_state.chat_saved = False
if 'processing_response' not in st.session_state:
    st.session_state.processing_response = False

# Function to start new chat
def new_chat():
    import time
    # Save current conversation to history if it has messages
    if st.session_state.messages:
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        
        # Check if this conversation is already saved (prevent duplicates)
        current_chat_id = st.session_state.chat_id
        already_saved = any(chat['id'] == current_chat_id for chat in st.session_state.chat_history)
        
        if not already_saved:
            # Create a summary of the current conversation
            conversation_summary = {
                'id': st.session_state.chat_id,
                'messages': st.session_state.messages.copy(),
                'timestamp': st.session_state.get('chat_timestamp', 'Recent'),
                'title': generate_chat_title(st.session_state.messages)
            }
            st.session_state.chat_history.append(conversation_summary)
            
            # Keep only last 20 conversations to prevent memory issues
            if len(st.session_state.chat_history) > 20:
                st.session_state.chat_history = st.session_state.chat_history[-20:]
            
            # Show that conversation was saved
            st.toast(f"💾 Conversation saved: '{conversation_summary['title']}'", icon="✅")
    
    # Start new conversation with unique ID
    st.session_state.messages = []
    st.session_state.chat_id = int(time.time() * 1000) + st.session_state.chat_counter
    st.session_state.chat_counter += 1
    st.session_state.chat_timestamp = "Just now"
    st.session_state.chat_saved = False  # Reset saved flag for new chat
    st.session_state.processing_response = False  # Reset processing flag
    
    # Clear graph-related data
    st.session_state.last_user_query = ""
    st.session_state.last_ocean_response = None

# Function to generate chat title from first message
def generate_chat_title(messages):
    if messages and len(messages) > 0:
        first_message = messages[0]["content"]
        # Truncate to first 50 characters for title
        title = first_message[:50] + "..." if len(first_message) > 50 else first_message
        return title
    return "New Conversation"

# Function to load previous chat
def load_chat(chat_id):
    if 'chat_history' in st.session_state:
        for chat in st.session_state.chat_history:
            if chat['id'] == chat_id:
                st.session_state.messages = chat['messages'].copy()
                st.session_state.chat_id = chat_id
                st.session_state.chat_saved = True  # Mark as saved since it's from history
                st.session_state.processing_response = False  # Reset processing flag
                break

# Function to clear chat history
def clear_chat_history():
    if 'chat_history' in st.session_state:
        st.session_state.chat_history = []
    st.session_state.messages = []
    import time
    st.session_state.chat_id = int(time.time() * 1000)
    st.session_state.chat_counter = 0
    st.session_state.processing_response = False  # Reset processing flag
    
    # Clear graph-related data
    st.session_state.last_user_query = ""
    st.session_state.last_ocean_response = None

# All query processing now handled by FinalChatEngine (Argovis + Mistral)

# Beautiful Figma-inspired CSS with attractive colors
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
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Inter', 'Helvetica Neue', sans-serif !important;
        overflow: hidden; /* prevent page scroll; we'll scroll inside panel */
    }
    html, body { height: 100%; overflow: hidden; }
    
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* Professional sidebar styling */
    .css-1d391kg {
        background: rgba(0, 0, 0, 0.15) !important;
        backdrop-filter: blur(25px) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.15) !important;
        box-shadow: 4px 0 20px rgba(0, 0, 0, 0.1) !important;
    }
    
    /* Sidebar header enhancement */
    .css-1d391kg .stMarkdown {
        margin-bottom: 0 !important;
    }
    
    /* ChatGPT-style full height layout */
    .main .block-container {
        padding: 0 !important;
        max-width: 100% !important;
        margin: 0 !important;
        height: 100vh !important;
    }
    
    .stApp {
        height: 100vh !important;
        overflow: hidden !important;
    }
    
    /* Font family */
    .stApp {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Inter', sans-serif !important;
    }
    
    /* Sidebar content styling */
    .sidebar-content {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 20px;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    /* Professional logo and branding */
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
    
    .logo-section:hover {
        background: rgba(255, 255, 255, 0.15);
        transform: translateY(-2px);
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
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
        position: relative;
        overflow: hidden;
    }
    
    .logo-icon::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(45deg, rgba(255,255,255,0.2), transparent);
        border-radius: 14px;
    }
    
    .logo-text {
        font-size: 26px;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea, #f093fb, #4facfe);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -0.8px;
        text-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    /* Professional button styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea, #764ba2) !important;
        border: none !important;
        border-radius: 14px !important;
        color: white !important;
        padding: 14px 18px !important;
        font-weight: 600 !important;
        width: 100% !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.3) !important;
        font-size: 15px !important;
        text-align: left !important;
        position: relative !important;
        overflow: hidden !important;
    }
    
    .stButton > button::before {
        content: '' !important;
        position: absolute !important;
        top: 0 !important;
        left: -100% !important;
        width: 100% !important;
        height: 100% !important;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent) !important;
        transition: left 0.5s !important;
    }
    
    .stButton > button:hover::before {
        left: 100% !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 12px 32px rgba(102, 126, 234, 0.4) !important;
        background: linear-gradient(135deg, #7c8ef0, #8a5bb8) !important;
    }
    
    /* Chat history button styling */
    .stButton > button[data-testid*="load_chat"] {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        font-weight: 400 !important;
        font-size: 13px !important;
        padding: 10px 12px !important;
        margin-bottom: 6px !important;
    }
    
    .stButton > button[data-testid*="load_chat"]:hover {
        background: rgba(255, 255, 255, 0.12) !important;
        border-color: rgba(255, 255, 255, 0.2) !important;
        transform: translateX(4px) !important;
    }
    
    /* Professional chat history styling */
    .history-section {
        margin-bottom: 28px;
    }
    
    .history-title {
        color: rgba(255, 255, 255, 0.7);
        font-size: 13px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        margin-bottom: 16px;
        padding: 0 8px;
        position: relative;
    }
    
    .history-title::after {
        content: '';
        position: absolute;
        bottom: -4px;
        left: 8px;
        width: 30px;
        height: 2px;
        background: linear-gradient(90deg, #667eea, #f093fb);
        border-radius: 1px;
    }
    
    .history-item {
        padding: 14px 18px;
        border-radius: 12px;
        color: rgba(255, 255, 255, 0.85);
        font-size: 14px;
        cursor: pointer;
        margin-bottom: 8px;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        display: flex;
        align-items: center;
        gap: 12px;
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        position: relative;
        overflow: hidden;
    }
    
    .history-item::before {
        content: '';
        position: absolute;
        left: 0;
        top: 0;
        width: 3px;
        height: 100%;
        background: linear-gradient(135deg, #667eea, #f093fb);
        transform: scaleY(0);
        transition: transform 0.3s ease;
    }
    
    .history-item:hover::before {
        transform: scaleY(1);
    }
    
    .history-item:hover {
        background: rgba(255, 255, 255, 0.15);
        color: white;
        transform: translateX(6px);
        border-color: rgba(255, 255, 255, 0.25);
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
    }
    
    /* Clean layout */
    .stApp > div {
        padding-bottom: 0 !important;
    }
    
    .welcome-center {
        display: flex;
        flex-direction: column;
        align-items: flex-start; /* align left/top */
        justify-content: flex-start; /* start at the top */
        min-height: auto; /* remove vertical centering by viewport */
        text-align: left;
        padding: 20px 0 0 0; /* reduce top padding */
        position: relative;
    }
    
    .welcome-center::before {
        content: '';
        position: absolute;
        top: 0;
        left: 50%;
        transform: translateX(-50%);
        width: 100px;
        height: 4px;
        background: linear-gradient(90deg, #667eea, #f093fb, #4facfe);
        border-radius: 2px;
        opacity: 0.6;
    }
    
    /* Main content area */
    .main .block-container {
        padding: 1rem 2rem !important;
        max-width: 1200px !important;
        margin: 0 auto !important;
    }
    
    /* Professional welcome screen */
    .welcome-screen {
        margin: 0;
        padding: 8px 0 0 0;
        display: flex;
        flex-direction: column;
        align-items: flex-start;
        text-align: left;
        width: 100%;
        max-width: 700px;
        position: relative;
    }
    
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
        text-shadow: 0 4px 8px rgba(0,0,0,0.1);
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
        text-align: left;
        display: block;
        font-weight: 400;
        text-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .welcome-features {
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
        display: block;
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
    
    .example-cards {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
        gap: 16px;
        max-width: 700px;
        width: 100%;
    }
    
    .example-card {
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.12);
        border-radius: 16px;
        padding: 18px;
        cursor: pointer;
        transition: all 0.3s ease;
        text-align: left;
        backdrop-filter: blur(10px);
    }
    
    .example-card:hover {
        background: rgba(255, 255, 255, 0.15);
        transform: translateY(-4px);
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.2);
        border-color: rgba(255, 255, 255, 0.2);
    }
    
    .example-card h3 {
        font-size: 15px;
        font-weight: 600;
        margin-bottom: 8px;
        color: white;
    }
    
    .example-card p {
        font-size: 13px;
        color: rgba(255, 255, 255, 0.7);
        margin: 0;
        line-height: 1.4;
    }
    
    /* Professional messages styling */
    .messages-list {
        display: flex;
        flex-direction: column;
        gap: 28px;
        padding: 30px 0;
        min-height: 0;
    }
    
    /* Professional message bubbles */
    .message {
        display: flex;
        align-items: flex-start;
        gap: 16px;
        max-width: 85%;
        margin-bottom: 28px;
        animation: messageSlideIn 0.4s cubic-bezier(0.4, 0, 0.2, 1);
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
        position: relative;
        overflow: hidden;
    }
    
    .message-avatar::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(45deg, rgba(255,255,255,0.2), transparent);
        border-radius: 50%;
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
        position: relative;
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
    
    .message-content::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(135deg, rgba(255,255,255,0.1), transparent);
        border-radius: inherit;
        pointer-events: none;
    }
    
    /* Messages panel (self-contained) */
    .messages-section {
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(18px);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 16px;
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.18);
        height: 72vh;
        max-height: 78vh;
        padding: 0;
        display: flex;
        flex-direction: column;
        overflow: hidden;
    }
    .chat-header-compact {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 10px 14px;
        border-bottom: 1px solid rgba(255,255,255,0.12);
        background: linear-gradient(180deg, rgba(255,255,255,0.08), rgba(255,255,255,0.04));
        flex: 0 0 auto;
    }
    .chatbot-avatar { width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center; background: linear-gradient(135deg, #00b4d8, #48cae4); color: #06364a; box-shadow: 0 4px 14px rgba(0,0,0,0.2); font-size: 16px; }
    .chatbot-meta { display: flex; flex-direction: column; line-height: 1.1; }
    .chatbot-name { font-weight: 700; color: #fff; font-size: 14px; }
    .chatbot-status { color: rgba(255,255,255,0.7); font-size: 12px; }

    /* Scrollable area inside panel */
    .messages-body {
        flex: 1 1 auto;
        overflow-y: auto;
        padding: 16px 12px 12px 12px;
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
        align-items: stretch;
        gap: 16px;
        scroll-behavior: smooth;
    }

    /* Composer (WhatsApp-like input row) */
    .composer {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 8px 12px;
        border-top: 1px solid rgba(255,255,255,0.12);
        background: linear-gradient(180deg, rgba(255,255,255,0.08), rgba(255,255,255,0.04));
        flex: 0 0 auto;
    }
    .composer .stTextInput { flex: 1 1 auto; }
    
    .messages-section::-webkit-scrollbar {
        width: 6px;
    }
    
    .messages-section::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 3px;
    }
    
    .messages-section::-webkit-scrollbar-thumb {
        background: rgba(255, 255, 255, 0.2);
        border-radius: 3px;
    }
    
    .messages-section::-webkit-scrollbar-thumb:hover {
        background: rgba(255, 255, 255, 0.3);
    }
    
    /* Professional input styling */
    .stTextInput > div > div > input {
        background: transparent !important;
        border: none !important;
        border-radius: 20px !important;
        color: white !important;
        padding: 16px 24px !important;
        font-size: 16px !important;
        outline: none !important;
        height: 50px !important;
        box-sizing: border-box !important;
        font-weight: 400 !important;
        letter-spacing: 0.3px !important;
        width: 100% !important;
    }
    
    .stTextInput > div > div > input:focus {
        outline: none !important;
        box-shadow: none !important;
        border: none !important;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: rgba(255, 255, 255, 0.6) !important;
        font-weight: 400 !important;
    }
    
    .stTextInput > div {
        border: none !important;
    }
    
    .stTextInput {
        margin-bottom: 0 !important;
    }
    
    /* Professional send button styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea, #764ba2) !important;
        border: none !important;
        border-radius: 20px !important;
        color: white !important;
        padding: 14px 24px !important;
        font-size: 15px !important;
        font-weight: 600 !important;
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4) !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        width: 100% !important;
        height: 50px !important;
        min-width: 80px !important;
        position: relative !important;
        overflow: hidden !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.5) !important;
        background: linear-gradient(135deg, #7c8ef0, #8a5bb8) !important;
    }
    
    /* Form styling - ensure always visible */
    .stForm {
        border: none !important;
        background: transparent !important;
        display: block !important;
        visibility: visible !important;
    }
    
    .stForm > div {
        gap: 0 !important;
        display: flex !important;
        visibility: visible !important;
    }
    
    /* Ensure input container stays visible */
    .stTextInput {
        display: block !important;
        visibility: visible !important;
    }
    
    .stTextInput > div {
        display: block !important;
        visibility: visible !important;
    }
    

    
    /* Responsive design */
    @media (max-width: 768px) {
        .chat-container {
            margin: 10px 0;
            border-radius: 16px;
            min-height: 70vh;
        }
        
        .welcome-title {
            font-size: 28px;
        }
        
        .example-cards {
            grid-template-columns: 1fr;
        }
        
        .message {
            max-width: 90%;
        }
        
        .messages-area {
            padding: 16px;
        }
        
        .input-area {
            padding: 16px;
        }
        
        .chat-header {
            padding: 16px 20px;
        }
    }
    
    /* Animation for smooth message appearance */
    .message {
        animation: messageSlideIn 0.3s ease-out;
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
    
    /* Ensure proper message spacing */
    .message:first-child {
        margin-top: 20px;
    }
    
    .message:last-child {
        margin-bottom: 20px;
    }
    
    /* Auto-scroll behavior */
    .messages-section {
        scroll-behavior: smooth;
    }
    
    /* Scrollbar styling for messages */
    .messages-section::-webkit-scrollbar {
        width: 6px;
    }
    
    .messages-section::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 3px;
    }
    
    .messages-section::-webkit-scrollbar-thumb {
        background: rgba(255, 255, 255, 0.2);
        border-radius: 3px;
    }
    
    .messages-section::-webkit-scrollbar-thumb:hover {
        background: rgba(255, 255, 255, 0.3);
    }
    
    /* Professional animations and effects */
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.7; }
    }
    
    .welcome-screen {
        animation: fadeInUp 0.8s ease-out;
    }
    
    .feature-item {
        animation: fadeInUp 0.8s ease-out;
        animation-delay: 0.2s;
        animation-fill-mode: both;
    }
    
    .feature-item:nth-child(2) {
        animation-delay: 0.4s;
    }
    
    .feature-item:nth-child(3) {
        animation-delay: 0.6s;
    }
    
    /* Loading indicator */
    .stSpinner {
        background: rgba(255, 255, 255, 0.1) !important;
        backdrop-filter: blur(15px) !important;
        border-radius: 12px !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
    }
    
    /* Professional scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: rgba(255, 255, 255, 0.2);
        border-radius: 4px;
        transition: background 0.3s ease;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(255, 255, 255, 0.3);
    }
</style>

<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
""", unsafe_allow_html=True)

# Sidebar with proper Streamlit components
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
    
    # Demo graph button
    if st.button("📊 Demo Graphs", key="demo_graphs", help="Show sample ocean data graphs"):
        # Add a demo message that triggers graph generation
        st.session_state.messages.append({"role": "user", "content": "Show me ocean data graphs"})
        st.session_state.last_user_query = "Show me ocean data graphs"
        st.session_state.last_ocean_response = None  # This will trigger sample data
        st.rerun()
    
    st.markdown("---")
    
    # Chat history - Dynamic based on actual conversations
    if 'chat_history' in st.session_state and st.session_state.chat_history:
        st.markdown('<div class="history-section">', unsafe_allow_html=True)
        st.markdown('<div class="history-title">Recent Conversations</div>', unsafe_allow_html=True)
        
        # Show last 5 conversations
        recent_chats = st.session_state.chat_history[-5:]
        for i, chat in enumerate(reversed(recent_chats)):  # Show newest first
            # Create more unique key to prevent duplicates
            unique_key = f"load_chat_{chat['id']}_{i}_{st.session_state.chat_counter}"
            
            # Truncate title for better display
            display_title = chat['title'][:40] + "..." if len(chat['title']) > 40 else chat['title']
            
            if st.button(
                f"💬 {display_title}", 
                key=unique_key, 
                help=f"Load conversation: '{chat['title']}' from {chat['timestamp']}"
            ):
                load_chat(chat['id'])
                st.toast(f"📂 Loaded conversation: '{chat['title']}'", icon="✅")
                st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Add clear history button
        st.markdown("---")
        if st.button("🗑️ Clear History", key="clear_history", help="Clear all conversation history"):
            clear_chat_history()
            st.rerun()
    else:
        # Default placeholder when no history
        st.markdown("""
        <div class="history-section">
            <div class="history-title">Recent Conversations</div>
            <div style="color: rgba(255, 255, 255, 0.5); font-size: 14px; padding: 12px 16px; text-align: center;">
                No previous conversations yet.<br>Start chatting to build your history!
            </div>
        </div>
        """, unsafe_allow_html=True)

# ChatGPT-style layout: Title at top, messages in middle, input at bottom
st.markdown("""
<div style="
    display: flex;
    flex-direction: column;
    height: 100vh;
    max-width: 900px;
    margin: 0 auto;
    padding: 0;
">
""", unsafe_allow_html=True)

# FloatChat title/logo at the very top - fixed
st.markdown("""
<div style="
    text-align: center;
    padding: 20px;
    color: rgba(255, 255, 255, 0.9);
    flex-shrink: 0;
">
    <div style="font-size: 48px; margin-bottom: 15px;">🌊</div>
    <h1 style="color: white; margin-bottom: 8px; font-size: 32px; font-weight: 600;">FloatChat Ocean Assistant</h1>
    <p style="font-size: 16px; color: rgba(255, 255, 255, 0.7); margin-bottom: 5px;">Ask me anything about ocean data from the global ARGO float network!</p>
    <p style="font-size: 14px; color: rgba(102, 255, 102, 0.8);">
        🟢 Live Argovis API + Mistral AI
    </p>
</div>
""", unsafe_allow_html=True)

# Messages area - non-forced auto-scroll so page starts at top
st.markdown("""
<div style="
    flex: 1;
    overflow-y: auto;
    padding: 20px;
    margin: 10px 0;
">
""", unsafe_allow_html=True)

def _user_asked_for_values_or_graph(q: str):
    ql = q.lower()
    return any(k in ql for k in [
        'values', 'raw data', 'table', 'show data', 'numbers', 'list the data', 'graph', 'plot', 'chart', 'visualize'
    ])

def _user_asked_for_graph(q: str):
    """Detect if user specifically asked for graphs/charts/plots"""
    ql = q.lower()
    graph_keywords = [
        'graph', 'plot', 'chart', 'visualize', 'visualization', 'show me a graph',
        'create a plot', 'draw a chart', 'make a graph', 'display chart',
        'temperature graph', 'salinity plot', 'depth chart', 'ocean graph',
        'profile plot', 'time series', 'scatter plot', 'line graph'
    ]
    return any(k in ql for k in graph_keywords)

def create_sample_ocean_data():
    """Create sample ocean data for demonstration purposes"""
    import random
    import numpy as np
    
    # Generate sample depth profile data
    depths = np.linspace(0, 2000, 50)
    temperatures = 25 - 0.01 * depths + np.random.normal(0, 0.5, len(depths))
    salinities = 35 + 0.001 * depths + np.random.normal(0, 0.1, len(depths))
    
    return {
        'ocean_data': {
            'success': True,
            'data': {
                'samples': {
                    'temperature': temperatures.tolist(),
                    'salinity': salinities.tolist(),
                    'pressure': depths.tolist()
                },
                'latest_profile': {
                    'paired': {
                        'depth': depths.tolist(),
                        'temperature': temperatures.tolist(),
                        'salinity': salinities.tolist()
                    }
                },
                'temperature_stats': {
                    'min': float(np.min(temperatures)),
                    'max': float(np.max(temperatures)),
                    'mean': float(np.mean(temperatures))
                },
                'salinity_stats': {
                    'min': float(np.min(salinities)),
                    'max': float(np.max(salinities)),
                    'mean': float(np.mean(salinities))
                },
                'depth_stats': {
                    'min': float(np.min(depths)),
                    'max': float(np.max(depths)),
                    'mean': float(np.mean(depths))
                }
            }
        }
    }

def create_ocean_data_graphs(data_resp, user_query):
    """Create various types of graphs based on available ocean data"""
    if not data_resp or not data_resp.get('ocean_data', {}).get('success'):
        return None
    
    data = data_resp['ocean_data'].get('data', {})
    graphs = []
    
    # Get sample data
    samples = data.get('samples', {})
    latest_profile = data.get('latest_profile', {})
    paired = latest_profile.get('paired', {}) if latest_profile else {}
    
    # 1. Temperature vs Depth Profile
    if paired.get('depth') and paired.get('temperature'):
        depth = np.array(paired['depth'])
        temp = np.array(paired['temperature'])
        
        # Remove invalid values
        valid_mask = ~(np.isnan(depth) | np.isnan(temp))
        depth_clean = depth[valid_mask]
        temp_clean = temp[valid_mask]
        
        if len(depth_clean) > 0:
            fig1 = go.Figure()
            fig1.add_trace(go.Scatter(
                x=temp_clean, y=-depth_clean,  # Negative depth for ocean convention
                mode='lines+markers',
                name='Temperature',
                line=dict(color='#ff6b6b', width=3),
                marker=dict(size=6, color='#ff6b6b')
            ))
            fig1.update_layout(
                title='Temperature Profile vs Depth',
                xaxis_title='Temperature (°C)',
                yaxis_title='Depth (m)',
                template='plotly_dark',
                height=400,
                showlegend=True
            )
            graphs.append(("Temperature Profile", fig1))
    
    # 2. Salinity vs Depth Profile
    if paired.get('depth') and paired.get('salinity'):
        depth = np.array(paired['depth'])
        sal = np.array(paired['salinity'])
        
        valid_mask = ~(np.isnan(depth) | np.isnan(sal))
        depth_clean = depth[valid_mask]
        sal_clean = sal[valid_mask]
        
        if len(depth_clean) > 0:
            fig2 = go.Figure()
            fig2.add_trace(go.Scatter(
                x=sal_clean, y=-depth_clean,
                mode='lines+markers',
                name='Salinity',
                line=dict(color='#4ecdc4', width=3),
                marker=dict(size=6, color='#4ecdc4')
            ))
            fig2.update_layout(
                title='Salinity Profile vs Depth',
                xaxis_title='Salinity (PSU)',
                yaxis_title='Depth (m)',
                template='plotly_dark',
                height=400,
                showlegend=True
            )
            graphs.append(("Salinity Profile", fig2))
    
    # 3. Combined Temperature and Salinity Profile (Side by Side)
    if (paired.get('depth') and paired.get('temperature') and paired.get('salinity')):
        depth = np.array(paired['depth'])
        temp = np.array(paired['temperature'])
        sal = np.array(paired['salinity'])
        
        valid_mask = ~(np.isnan(depth) | np.isnan(temp) | np.isnan(sal))
        depth_clean = depth[valid_mask]
        temp_clean = temp[valid_mask]
        sal_clean = sal[valid_mask]
        
        if len(depth_clean) > 0:
            # Create subplots side by side instead of secondary axes
            fig3 = make_subplots(
                rows=1, cols=2,
                subplot_titles=('Temperature Profile', 'Salinity Profile'),
                specs=[[{"secondary_y": False}, {"secondary_y": False}]]
            )
            
            # Temperature
            fig3.add_trace(
                go.Scatter(x=temp_clean, y=-depth_clean, name="Temperature", 
                          line=dict(color='#ff6b6b', width=3)),
                row=1, col=1
            )
            
            # Salinity
            fig3.add_trace(
                go.Scatter(x=sal_clean, y=-depth_clean, name="Salinity",
                          line=dict(color='#4ecdc4', width=3)),
                row=1, col=2
            )
            
            # Update axes
            fig3.update_xaxes(title_text="Temperature (°C)", row=1, col=1)
            fig3.update_xaxes(title_text="Salinity (PSU)", row=1, col=2)
            fig3.update_yaxes(title_text="Depth (m)", row=1, col=1)
            fig3.update_yaxes(title_text="Depth (m)", row=1, col=2)
            
            fig3.update_layout(
                title_text="Temperature & Salinity Profiles",
                template='plotly_dark',
                height=500,
                showlegend=True
            )
            graphs.append(("Combined Profile", fig3))
    
    # 4. Temperature vs Salinity Scatter Plot
    if samples.get('temperature') and samples.get('salinity'):
        temp_samples = np.array(samples['temperature'])
        sal_samples = np.array(samples['salinity'])
        
        valid_mask = ~(np.isnan(temp_samples) | np.isnan(sal_samples))
        temp_clean = temp_samples[valid_mask]
        sal_clean = sal_samples[valid_mask]
        
        if len(temp_clean) > 0:
            fig4 = go.Figure()
            fig4.add_trace(go.Scatter(
                x=temp_clean, y=sal_clean,
                mode='markers',
                name='T-S Points',
                marker=dict(
                    size=8,
                    color=temp_clean,
                    colorscale='Viridis',
                    showscale=True,
                    colorbar=dict(title="Temperature (°C)")
                )
            ))
            fig4.update_layout(
                title='Temperature vs Salinity Scatter Plot',
                xaxis_title='Temperature (°C)',
                yaxis_title='Salinity (PSU)',
                template='plotly_dark',
                height=400
            )
            graphs.append(("T-S Diagram", fig4))
    
    # 5. Statistics Bar Chart
    stats_data = []
    for key in ['temperature_stats', 'salinity_stats', 'depth_stats']:
        if data.get(key):
            stats = data[key]
            stats_data.append({
                'Parameter': key.replace('_', ' ').title(),
                'Min': stats.get('min', 0),
                'Max': stats.get('max', 0),
                'Mean': stats.get('mean', 0)
            })
    
    if stats_data:
        df_stats = pd.DataFrame(stats_data)
        fig5 = go.Figure()
        
        for col in ['Min', 'Max', 'Mean']:
            fig5.add_trace(go.Bar(
                name=col,
                x=df_stats['Parameter'],
                y=df_stats[col],
                text=df_stats[col].round(2),
                textposition='auto',
            ))
        
        fig5.update_layout(
            title='Ocean Data Statistics',
            xaxis_title='Parameters',
            yaxis_title='Values',
            barmode='group',
            template='plotly_dark',
            height=400
        )
        graphs.append(("Statistics", fig5))
    
    return graphs

if st.session_state.messages:
    # Display messages in chronological order (like ChatGPT)
    for i, message in enumerate(st.session_state.messages):
        if message["role"] == "user":
            # Escape HTML in message content to prevent code display
            import html
            escaped_content = html.escape(message["content"])
            st.markdown(f"""
            <div class="message user-message" style="margin-bottom: 20px;">
                <div class="message-avatar user-avatar">
                    <i class="fas fa-user"></i>
                </div>
                <div class="message-content">{escaped_content}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            # Escape HTML in message content to prevent code display
            import html
            escaped_content = html.escape(message["content"])
            st.markdown(f"""
            <div class="message ai-message" style="margin-bottom: 20px;">
                <div class="message-avatar ai-avatar">
                    <i class="fas fa-water"></i>
                </div>
                <div class="message-content">{escaped_content}</div>
            </div>
            """, unsafe_allow_html=True)
            # Data rendering moved to messages area section below
else:
    # Show a simple message when no conversation has started
    st.markdown("""
    <div style="
        text-align: center;
        padding: 40px 20px;
        color: rgba(255, 255, 255, 0.6);
        font-size: 16px;
    ">
        <p>Start a conversation by typing your question below! 👇</p>
    </div>
    """, unsafe_allow_html=True)

# Inline data section inside the scrollable messages area so it is visible
# Only show graphs if there are messages in the conversation and user asked for graphs
if (st.session_state.get('last_user_query') and 
    st.session_state.get('messages') and 
    len(st.session_state.messages) > 0):
    
    user_query = st.session_state.last_user_query
    data_resp = st.session_state.get('last_ocean_response')
    
    # Check if user asked for graphs specifically
    if _user_asked_for_graph(user_query):
        st.markdown("### 📊 **Ocean Data Visualizations**")
        
        # Try to create graphs from real data first
        graphs = None
        if data_resp:
            graphs = create_ocean_data_graphs(data_resp, user_query)
        
        if graphs:
            for graph_name, fig in graphs:
                st.markdown(f"**{graph_name}**")
                st.plotly_chart(fig, use_container_width=True)
                st.markdown("---")
        else:
            # If no real data available, create sample data for demonstration
            st.info("🌊 Creating sample ocean data visualization for demonstration...")
            sample_data = create_sample_ocean_data()
            sample_graphs = create_ocean_data_graphs(sample_data, user_query)
            
            if sample_graphs:
                for graph_name, fig in sample_graphs:
                    st.markdown(f"**{graph_name} (Sample Data)**")
                    st.plotly_chart(fig, use_container_width=True)
                    st.markdown("---")
            else:
                st.warning("No ocean data available for visualization. Try asking about specific ocean parameters like temperature or salinity.")
    
    # Show data tables if user asked for values/data
    elif data_resp and _user_asked_for_values_or_graph(user_query):
        if data_resp and data_resp.get('ocean_data', {}).get('success'):
            data = data_resp['ocean_data'].get('data', {})
            st.markdown("**Data statistics**")
            stats_rows = []
            for key in ['temperature_stats', 'salinity_stats', 'depth_stats']:
                if data.get(key):
                    row = {'metric': key.replace('_', ' ')}
                    row.update(data[key])
                    stats_rows.append(row)
            if stats_rows:
                st.dataframe(pd.DataFrame(stats_rows))

            samples = data.get('samples', {})
            if any(samples.get(k) for k in ['temperature','salinity','pressure']):
                st.markdown("**Sample values (first 200)**")
                df_samples = pd.DataFrame({k: v for k, v in samples.items() if v})
                st.dataframe(df_samples)

            # Full data table rows if available
            table_rows = data.get('table_rows')
            if table_rows:
                try:
                    total_count = data.get('table_row_count') or len(table_rows)
                    st.markdown(f"**Data table** (rows: {total_count})")
                    df_rows = pd.DataFrame(table_rows)
                    # Prefer a friendly column order when present
                    preferred_cols = [
                        'timestamp', 'lat', 'lon', 'pres', 'temp', 'psal', 'platform', 'platform_number', 'profile_id'
                    ]
                    cols = [c for c in preferred_cols if c in df_rows.columns]
                    if cols:
                        df_rows = df_rows[cols]
                    # Toggle to limit rows for performance
                    show_all = st.checkbox("Show all rows", value=False, key="show_all_table_rows")
                    preview_n = 200
                    st.dataframe(df_rows if show_all else df_rows.head(preview_n))
                    # Download CSV
                    csv_bytes = df_rows.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="Download CSV",
                        data=csv_bytes,
                        file_name="argo_profiles.csv",
                        mime="text/csv",
                        key="download_argo_profiles_csv"
                    )
                except Exception:
                    pass

            latest = data.get('latest_profile', {})
            paired = latest.get('paired', {}) if latest else {}
            depth = paired.get('depth') or []
            temp = paired.get('temperature') or []
            sal = paired.get('salinity') or []
            if depth and (temp or sal):
                st.markdown("**Latest profile plot**")
                plot_df = pd.DataFrame({'Depth (dbar)': depth})
                if temp:
                    plot_df['Temperature (°C)'] = temp
                if sal:
                    plot_df['Salinity (PSU)'] = sal
                plot_df = plot_df.sort_values('Depth (dbar)')
                st.line_chart(plot_df.set_index('Depth (dbar)'))

st.markdown('</div>', unsafe_allow_html=True)  # Close messages area

# Input form at the bottom - fixed like ChatGPT
# Native sticky chat input (ChatGPT-like)
user_input = st.chat_input(
    "Ask about ocean data: 'Temperature in Indian Ocean' or 'Recent ARGO floats'",
    key="user_message_input"
)
st.markdown('</div>', unsafe_allow_html=True)  # Close main container

st.markdown('</div>', unsafe_allow_html=True)  # Close main chat container

# Handle message sending
if user_input and user_input.strip():
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Reset processing flag when new message is sent
    st.session_state.processing_response = False
    
    # Rerun to show user message and trigger AI response
    st.rerun()

# Remove previous forced auto-scroll so page starts at the top

# Process AI response if last message is from user and we're not already processing
if (st.session_state.messages and 
    st.session_state.messages[-1]["role"] == "user" and 
    not st.session_state.processing_response):
    
    # Set processing flag to prevent duplicate processing
    st.session_state.processing_response = True
    
    # Show processing message
    with st.spinner("🤖 FloatChat is thinking..."):
        try:
            # Build conversation context for the AI
            conversation_context = ""
            
            # Include recent conversation history (last 10 messages for context)
            recent_messages = st.session_state.messages[-10:] if len(st.session_state.messages) > 10 else st.session_state.messages
            
            for msg in recent_messages[:-1]:  # Exclude the current message
                if msg["role"] == "user":
                    conversation_context += f"User: {msg['content']}\n"
                else:
                    conversation_context += f"Assistant: {msg['content']}\n"
            
            # Current user message
            current_query = st.session_state.messages[-1]["content"]
            
            # Use FINAL dual-API system: Argovis for data + Mistral for AI
            response = st.session_state.final_chat_engine.process_query(current_query, conversation_context)
            ai_response = response.get('text', 'I can help you explore live ARGO ocean data with AI-powered insights!')
            st.session_state.last_ocean_response = response
            st.session_state.last_user_query = current_query
            
        except Exception as e:
            ai_response = f"""🌊 FloatChat - Live Ocean Data Assistant

I'm connected to the Argovis database for real-time ocean data!

Available data:
• Current ARGO float measurements
• Real-time temperature and salinity profiles  
• Geographic ocean analysis
• Platform-specific queries

Try asking:
• "Temperature in Indian Ocean"
• "Recent ARGO float data"
• "Salinity at coordinates 15°N, 68°E"
• "Ocean conditions in Arabian Sea"

Ready to provide live oceanographic insights! Error: {str(e)}"""
    
    # Add AI response
    st.session_state.messages.append({"role": "assistant", "content": ai_response})
    
    # Reset processing flag
    st.session_state.processing_response = False
    
    # Rerun to update display
    st.rerun()

# Reset processing flag if we're not in a processing state
elif st.session_state.processing_response:
    st.session_state.processing_response = False