import streamlit as st
from models.chat_engine import ChatEngine

# Page config
st.set_page_config(
    page_title="FloatChat - ARGO Ocean Data Discovery",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize session state
if 'chat_engine' not in st.session_state:
    st.session_state.chat_engine = ChatEngine()
if 'messages' not in st.session_state:
    st.session_state.messages = []

# Custom CSS for the beautiful design
st.markdown("""
<style>
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stDeployButton {display: none;}
    
    /* Full screen */
    .main .block-container {
        padding: 0;
        max-width: 100%;
    }
    
    .stApp {
        background: linear-gradient(to bottom, #0a2a43, #1a4a72);
    }
    
    /* Main layout */
    .chat-interface {
        display: flex;
        height: 100vh;
        color: #e6f7ff;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    
    .sidebar {
        width: 260px;
        background: rgba(10, 32, 58, 0.8);
        padding: 20px;
        box-shadow: 2px 0 10px rgba(0, 0, 0, 0.3);
    }
    
    .logo {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 20px;
        padding-bottom: 20px;
        border-bottom: 1px solid #2a5c8a;
    }
    
    .logo-icon {
        font-size: 24px;
        color: #4ecdc4;
    }
    
    .logo-text {
        font-size: 18px;
        font-weight: bold;
        background: linear-gradient(to right, #4ecdc4, #3b9ae1);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .new-chat {
        background: linear-gradient(to right, #3b9ae1, #4ecdc4);
        border: none;
        border-radius: 6px;
        color: white;
        padding: 12px;
        width: 100%;
        font-weight: bold;
        cursor: pointer;
        margin-bottom: 20px;
    }
    
    .history-item {
        padding: 10px;
        margin: 5px 0;
        border-radius: 6px;
        font-size: 14px;
        color: #7fcdff;
        cursor: pointer;
    }
    
    .history-item:hover {
        background: rgba(59, 154, 225, 0.2);
    }
    
    .main-content {
        flex: 1;
        display: flex;
        flex-direction: column;
        background: rgba(10, 32, 58, 0.4);
    }
    
    .chat-area {
        flex: 1;
        padding: 20px;
        overflow-y: auto;
    }
    
    .welcome {
        text-align: center;
        padding: 50px 20px;
    }
    
    .welcome h1 {
        font-size: 32px;
        margin-bottom: 20px;
        background: linear-gradient(to right, #4ecdc4, #3b9ae1);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .welcome p {
        font-size: 18px;
        color: #7fcdff;
        margin-bottom: 30px;
    }
    
    .examples {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 15px;
        max-width: 700px;
        margin: 0 auto;
    }
    
    .example {
        padding: 15px;
        background: rgba(59, 154, 225, 0.2);
        border-radius: 8px;
        border: 1px solid rgba(59, 154, 225, 0.3);
        cursor: pointer;
        transition: all 0.3s;
    }
    
    .example:hover {
        background: rgba(59, 154, 225, 0.3);
        transform: translateY(-2px);
    }
    
    .message {
        margin: 10px 0;
        padding: 15px 20px;
        border-radius: 12px;
        max-width: 80%;
    }
    
    .user-msg {
        background: linear-gradient(to right, #3b9ae1, #4ecdc4);
        color: white;
        margin-left: auto;
    }
    
    .ai-msg {
        background: rgba(236, 248, 255, 0.9);
        color: #0a2a43;
        margin-right: auto;
    }
    
    .input-area {
        padding: 20px;
        border-top: 1px solid #2a5c8a;
    }
    
    .stTextInput > div > div > input {
        background: rgba(236, 248, 255, 0.1) !important;
        border: 1px solid #3b9ae1 !important;
        border-radius: 20px !important;
        color: #e6f7ff !important;
        padding: 14px 20px !important;
    }
    
    .stButton > button {
        background: linear-gradient(to right, #3b9ae1, #4ecdc4) !important;
        color: white !important;
        border: none !important;
        border-radius: 20px !important;
        padding: 10px 20px !important;
    }
    
    .footer {
        text-align: center;
        padding: 15px;
        color: #7fcdff;
        font-size: 12px;
        border-top: 1px solid #2a5c8a;
    }
</style>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
""", unsafe_allow_html=True)

# Main interface
st.markdown("""
<div class="chat-interface">
    <div class="sidebar">
        <div class="logo">
            <i class="fas fa-water logo-icon"></i>
            <span class="logo-text">FloatChat</span>
        </div>
        <button class="new-chat" onclick="window.location.reload()">
            <i class="fas fa-plus"></i> New chat
        </button>
        <div class="history-item">💬 Salinity profiles near equator</div>
        <div class="history-item">💬 BGC parameters comparison</div>
        <div class="history-item">💬 Temperature data analysis</div>
        <div class="history-item">💬 ARGO float trajectories</div>
    </div>
    <div class="main-content">
""", unsafe_allow_html=True)

# Chat area
chat_container = st.container()

with chat_container:
    st.markdown('<div class="chat-area">', unsafe_allow_html=True)
    
    # Welcome screen or messages
    if not st.session_state.messages:
        st.markdown("""
        <div class="welcome">
            <h1>FloatChat - ARGO Ocean Data Discovery</h1>
            <p>Ask questions about oceanographic data, visualize ARGO float trajectories, and explore ocean parameters with AI-powered conversational interface.</p>
            <div class="examples">
                <div class="example">
                    <strong>Show me salinity profiles near the equator in March 2023</strong>
                </div>
                <div class="example">
                    <strong>Compare BGC parameters in the Arabian Sea for the last 6 months</strong>
                </div>
                <div class="example">
                    <strong>What are the nearest ARGO floats to this location?</strong>
                </div>
                <div class="example">
                    <strong>Visualize temperature-depth profiles from float 2902743</strong>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Display messages
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(f'<div class="message user-msg">{msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="message ai-msg">{msg["content"]}</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# Input area
st.markdown('<div class="input-area">', unsafe_allow_html=True)

# Simple input without form to avoid loops
col1, col2 = st.columns([5, 1])

with col1:
    user_input = st.text_input("", placeholder="Message FloatChat...", key="msg_input", label_visibility="collapsed")

with col2:
    send_clicked = st.button("🚀 Send", key="send_msg")

st.markdown('</div>', unsafe_allow_html=True)

# Footer
st.markdown("""
        <div class="footer">
            FloatChat - AI-Powered Conversational Interface for ARGO Ocean Data Discovery | INCOIS © 2024
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Handle message sending
if send_clicked and user_input:
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Get AI response
    try:
        response = st.session_state.chat_engine.process_query(user_input)
        ai_response = response.get('text', 'I can help you explore ARGO ocean data!')
    except Exception as e:
        ai_response = "I'm here to help you explore ARGO ocean data! I can assist with queries about temperature, salinity, BGC parameters, and float trajectories."
    
    # Add AI response
    st.session_state.messages.append({"role": "assistant", "content": ai_response})
    
    # Clear input and rerun
    st.session_state.msg_input = ""
    st.rerun()