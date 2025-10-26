import streamlit as st
from models.chat_engine import ChatEngine

# Page configuration
st.set_page_config(
    page_title="Ocean AI Assistant — Ministry of Earth Sciences (MoES) | Govt. of India",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize session state
if 'chat_engine' not in st.session_state:
    st.session_state.chat_engine = ChatEngine()
if 'messages' not in st.session_state:
    st.session_state.messages = []

# Hide Streamlit elements and add the beautiful CSS
st.markdown("""
<style>
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stDeployButton {display: none;}
    
    /* Remove default padding */
    .main .block-container {
        padding: 0;
        max-width: 100%;
    }
    
    /* Full screen oceanic background with MoES palette */
    .stApp {
        background: radial-gradient(1200px 800px at 20% -10%, rgba(255,255,255,0.06) 0%, rgba(255,255,255,0) 60%),
                    linear-gradient(135deg, #0a2a43 0%, #123f62 45%, #1f5c8f 100%);
        background-attachment: fixed;
    }
    
    /* Main container */
    .chat-container {
        display: flex;
        justify-content: center; /* keep horizontally centered */
        align-items: flex-start; /* move content to the top */
        min-height: 0; /* prevent vertical centering by viewport height */
        padding: 20px 20px 0 20px; /* more top-oriented spacing */
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
    }
    
    .chat-box {
        width: 90%;
        max-width: 800px;
        height: auto; /* shrink to content so it starts at top */
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.2);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        display: flex;
        flex-direction: column;
        overflow: hidden;
        color: white;
    }
    
    .header {
        padding: 20px;
        text-align: center;
        border-bottom: 1px solid rgba(255, 255, 255, 0.2);
        background: rgba(255, 255, 255, 0.05);
    }
    
    .logo {
        font-size: 2rem;
        font-weight: 700;
        margin-bottom: 6px;
        color: #ffffff;
        letter-spacing: 0.2px;
    }
    
    .subtitle {
        color: rgba(255, 255, 255, 0.85);
        font-size: 0.98rem;
        margin-bottom: 10px;
    }
    
    .model-badge {
        background: linear-gradient(135deg, #1b9aaa, #2ec4b6);
        color: #062535;
        padding: 6px 14px;
        border-radius: 14px;
        font-size: 0.78rem;
        font-weight: 700;
        display: inline-block;
        border: 1px solid rgba(255,255,255,0.32);
    }
    
    .messages-area {
        flex: 1;
        overflow-y: auto;
        padding: 20px;
        display: flex;
        flex-direction: column;
        gap: 15px;
    }
    
    .welcome {
        text-align: center;
        padding: 40px 20px;
    }
    
    .welcome h2 {
        font-size: 2rem;
        font-weight: 300;
        margin-bottom: 15px;
        color: rgba(255, 255, 255, 0.9);
    }
    
    .welcome p {
        font-size: 1.1rem;
        color: rgba(255, 255, 255, 0.7);
        margin-bottom: 30px;
        line-height: 1.6;
    }
    
    .examples {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
        gap: 15px;
        margin-top: 20px;
    }
    
    .example {
        background: rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 12px;
        padding: 15px;
        cursor: pointer;
        transition: all 0.3s ease;
        text-align: left;
    }
    
    .example:hover {
        background: rgba(255, 255, 255, 0.2);
        transform: translateY(-2px);
    }
    
    .message {
        display: flex;
        align-items: flex-start;
        gap: 12px;
        max-width: 85%;
    }
    
    .user-message {
        align-self: flex-end;
        flex-direction: row-reverse;
    }
    
    .avatar {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 16px;
        flex-shrink: 0;
    }
    
    .user-avatar {
        background: linear-gradient(45deg, #1b7898, #2aa8c7);
    }
    
    .ai-avatar {
        background: linear-gradient(45deg, #1ea896, #48cae4);
    }
    
    .message-content {
        padding: 12px 18px;
        border-radius: 18px;
        line-height: 1.5;
        font-size: 15px;
    }
    
    .user-message .message-content {
        background: rgba(30, 168, 150, 0.22);
        border: 1px solid rgba(46, 196, 182, 0.42);
    }
    
    .ai-message .message-content {
        background: rgba(255, 255, 255, 0.14);
        border: 1px solid rgba(255, 255, 255, 0.22);
    }
    
    .input-area {
        padding: 20px;
        border-top: 1px solid rgba(255, 255, 255, 0.2);
        background: rgba(255, 255, 255, 0.05);
    }
    
    .stTextInput > div > div > input {
        background: rgba(255, 255, 255, 0.12) !important;
        border: 1px solid rgba(255, 255, 255, 0.28) !important;
        border-radius: 24px !important;
        color: white !important;
        padding: 15px 60px 15px 18px !important;
        font-size: 16px !important;
        width: 100% !important;
        box-shadow: 0 4px 18px rgba(0,0,0,0.2) !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: rgba(46, 196, 182, 0.6) !important;
        box-shadow: 0 0 0 3px rgba(46, 196, 182, 0.22) !important;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: rgba(255, 255, 255, 0.6) !important;
    }
    
    .stButton > button {
        position: absolute !important;
        right: 8px !important;
        top: 50% !important;
        transform: translateY(-50%) !important;
        background: linear-gradient(135deg, #1b9aaa, #2ec4b6) !important;
        border: none !important;
        border-radius: 50% !important;
        width: 40px !important;
        height: 40px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        color: #062535 !important;
        font-size: 16px !important;
        box-shadow: 0 6px 20px rgba(0,0,0,0.25) !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-50%) scale(1.05) !important;
        box-shadow: 0 6px 20px rgba(46, 196, 182, 0.45) !important;
    }
    
    @media (max-width: 768px) {
        .chat-box {
            width: 95%;
            height: 95vh;
        }
        
        .logo {
            font-size: 2rem;
        }
        
        .examples {
            grid-template-columns: 1fr;
        }
    }
</style>

<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
""", unsafe_allow_html=True)

# Main chat interface
st.markdown("""
<div class="chat-container">
    <div class="chat-box">
        <div class="header">
            <div class="logo">🌊 FloatChat</div>
            <div class="subtitle">AI-Powered ARGO Ocean Data Discovery</div>
            <div class="model-badge">Powered by Mistral 7B</div>
        </div>
""", unsafe_allow_html=True)

# Messages area
messages_container = st.container()

with messages_container:
    st.markdown('<div class="messages-area">', unsafe_allow_html=True)
    
    # Show welcome screen if no messages
    if not st.session_state.messages:
        st.markdown("""
        <div class="welcome">
            <h2>Welcome to FloatChat</h2>
            <p>Ask me anything about oceanographic data, ARGO floats, temperature profiles, salinity measurements, and marine research. I'm here to help you explore the depths of ocean science!</p>
            
            <div class="examples">
                <div class="example">
                    <strong>🌊 Show me salinity profiles near the equator in March 2023</strong>
                </div>
                <div class="example">
                    <strong>📊 Compare BGC parameters in the Arabian Sea</strong>
                </div>
                <div class="example">
                    <strong>🎯 Find nearest ARGO floats to coordinates 15°N, 68°E</strong>
                </div>
                <div class="example">
                    <strong>📈 Visualize temperature-depth profiles</strong>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Display messages
    for message in st.session_state.messages:
        if message["role"] == "user":
            st.markdown(f"""
            <div class="message user-message">
                <div class="avatar user-avatar">
                    <i class="fas fa-user"></i>
                </div>
                <div class="message-content">{message["content"]}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="message ai-message">
                <div class="avatar ai-avatar">
                    <i class="fas fa-water"></i>
                </div>
                <div class="message-content">{message["content"]}</div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# Input area
st.markdown('<div class="input-area" style="position: relative;">', unsafe_allow_html=True)

# Create input form
with st.form(key="chat_form", clear_on_submit=True):
    col1, col2 = st.columns([10, 1])
    
    with col1:
        user_input = st.text_input(
            "",
            placeholder="Ask about ocean data, ARGO floats, or marine research...",
            key="user_message",
            label_visibility="collapsed"
        )
    
    with col2:
        send_button = st.form_submit_button("➤", help="Send message")

st.markdown('</div>', unsafe_allow_html=True)
st.markdown('</div></div>', unsafe_allow_html=True)

# Handle message sending
if send_button and user_input.strip():
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Show processing message
    with st.spinner("🤖 FloatChat is thinking..."):
        try:
            # Get AI response using Mistral
            response = st.session_state.chat_engine.process_query(user_input)
            ai_response = response.get('text', 'I can help you explore ARGO ocean data!')
        except Exception as e:
            ai_response = f"Hello! I'm FloatChat, your ARGO ocean data assistant. I can help you explore oceanographic data, analyze temperature and salinity profiles, and understand marine ecosystems. What would you like to know about ocean science? (Note: {str(e)})"
    
    # Add AI response
    st.session_state.messages.append({"role": "assistant", "content": ai_response})
    
    # Rerun to update display
    st.rerun()