import streamlit as st
from models.chat_engine import ChatEngine

# Page configuration
st.set_page_config(
    page_title="FloatChat - ARGO Ocean Data Discovery",
    page_icon="🌊",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Initialize session state
if 'chat_engine' not in st.session_state:
    st.session_state.chat_engine = ChatEngine()
if 'messages' not in st.session_state:
    st.session_state.messages = []

# Hide Streamlit elements and add minimal oceanic CSS
st.markdown("""
<style>
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stDeployButton {display: none;}
    
    /* Full screen oceanic background */
    .stApp {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        background-attachment: fixed;
    }
    
    /* Remove default padding */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 800px;
    }
    
    /* Main container */
    .chat-interface {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.2);
        padding: 2rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        min-height: 80vh;
        display: flex;
        flex-direction: column;
    }
    
    /* Header */
    .chat-header {
        text-align: center;
        margin-bottom: 2rem;
        padding-bottom: 1rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.2);
    }
    
    .logo {
        font-size: 2.5rem;
        font-weight: 300;
        color: white;
        margin-bottom: 0.5rem;
        background: linear-gradient(45deg, #00d4aa, #00a8ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .subtitle {
        color: rgba(255, 255, 255, 0.8);
        font-size: 1rem;
        margin-bottom: 0.5rem;
    }
    
    .model-badge {
        display: inline-block;
        background: linear-gradient(45deg, #00d4aa, #00a8ff);
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 15px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    
    /* Messages container */
    .messages-area {
        flex: 1;
        overflow-y: auto;
        margin-bottom: 1rem;
        min-height: 400px;
    }
    
    /* Welcome screen */
    .welcome {
        text-align: center;
        padding: 3rem 1rem;
        color: white;
    }
    
    .welcome h2 {
        font-size: 2rem;
        font-weight: 300;
        margin-bottom: 1rem;
        color: rgba(255, 255, 255, 0.9);
    }
    
    .welcome p {
        font-size: 1.1rem;
        color: rgba(255, 255, 255, 0.7);
        margin-bottom: 2rem;
        line-height: 1.6;
    }
    
    .example-prompts {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
        gap: 1rem;
        margin-top: 2rem;
    }
    
    .example-prompt {
        background: rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 12px;
        padding: 1rem;
        cursor: pointer;
        transition: all 0.3s ease;
        text-align: left;
    }
    
    .example-prompt:hover {
        background: rgba(255, 255, 255, 0.2);
        transform: translateY(-2px);
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
    }
    
    .example-prompt strong {
        color: white;
        font-size: 0.9rem;
    }
    
    /* Message styles */
    .message {
        margin-bottom: 1.5rem;
        display: flex;
        align-items: flex-start;
        gap: 0.75rem;
    }
    
    .message-avatar {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1rem;
        flex-shrink: 0;
    }
    
    .user-avatar {
        background: linear-gradient(45deg, #667eea, #764ba2);
        color: white;
    }
    
    .ai-avatar {
        background: linear-gradient(45deg, #00d4aa, #00a8ff);
        color: white;
    }
    
    .message-content {
        flex: 1;
        padding: 1rem 1.25rem;
        border-radius: 18px;
        line-height: 1.5;
        font-size: 0.95rem;
    }
    
    .user-message .message-content {
        background: rgba(102, 126, 234, 0.3);
        color: white;
        border: 1px solid rgba(102, 126, 234, 0.4);
        margin-left: auto;
        max-width: 80%;
    }
    
    .ai-message .message-content {
        background: rgba(255, 255, 255, 0.15);
        color: white;
        border: 1px solid rgba(255, 255, 255, 0.25);
        max-width: 85%;
    }
    
    /* Input area */
    .input-area {
        position: relative;
        margin-top: auto;
    }
    
    .stTextInput > div > div > input {
        background: rgba(255, 255, 255, 0.15) !important;
        border: 1px solid rgba(255, 255, 255, 0.3) !important;
        border-radius: 25px !important;
        color: white !important;
        padding: 1rem 3.5rem 1rem 1.5rem !important;
        font-size: 1rem !important;
        width: 100% !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1) !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: rgba(0, 212, 170, 0.6) !important;
        box-shadow: 0 0 0 3px rgba(0, 212, 170, 0.2) !important;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: rgba(255, 255, 255, 0.6) !important;
    }
    
    .stButton > button {
        position: absolute !important;
        right: 8px !important;
        top: 50% !important;
        transform: translateY(-50%) !important;
        background: linear-gradient(45deg, #00d4aa, #00a8ff) !important;
        border: none !important;
        border-radius: 50% !important;
        width: 40px !important;
        height: 40px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        color: white !important;
        font-size: 1.1rem !important;
        cursor: pointer !important;
        transition: all 0.2s !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-50%) scale(1.05) !important;
        box-shadow: 0 4px 15px rgba(0, 212, 170, 0.4) !important;
    }
    
    /* Typing indicator */
    .typing {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        color: rgba(255, 255, 255, 0.7);
        font-size: 0.9rem;
        padding: 0.75rem 1.25rem;
        background: rgba(255, 255, 255, 0.1);
        border-radius: 18px;
        margin-bottom: 1rem;
    }
    
    .typing-dots {
        display: flex;
        gap: 0.25rem;
    }
    
    .typing-dot {
        width: 6px;
        height: 6px;
        background: rgba(255, 255, 255, 0.6);
        border-radius: 50%;
        animation: typing 1.4s infinite ease-in-out;
    }
    
    .typing-dot:nth-child(1) { animation-delay: 0s; }
    .typing-dot:nth-child(2) { animation-delay: 0.2s; }
    .typing-dot:nth-child(3) { animation-delay: 0.4s; }
    
    @keyframes typing {
        0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
        30% { transform: translateY(-8px); opacity: 1; }
    }
    
    /* Responsive */
    @media (max-width: 768px) {
        .main .block-container {
            padding: 1rem;
        }
        
        .chat-interface {
            padding: 1.5rem;
        }
        
        .logo {
            font-size: 2rem;
        }
        
        .example-prompts {
            grid-template-columns: 1fr;
        }
    }
</style>

<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
""", unsafe_allow_html=True)

# Main chat interface
st.markdown("""
<div class="chat-interface">
    <div class="chat-header">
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
            
            <div class="example-prompts">
                <div class="example-prompt">
                    <strong>🌊 Show me salinity profiles near the equator in March 2023</strong>
                </div>
                <div class="example-prompt">
                    <strong>📊 Compare BGC parameters in the Arabian Sea</strong>
                </div>
                <div class="example-prompt">
                    <strong>🎯 Find nearest ARGO floats to coordinates 15°N, 68°E</strong>
                </div>
                <div class="example-prompt">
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
    
    st.markdown('</div>', unsafe_allow_html=True)

# Input area
st.markdown('<div class="input-area">', unsafe_allow_html=True)

# Create columns for input layout
col1, col2 = st.columns([10, 1])

with col1:
    user_input = st.text_input(
        "",
        placeholder="Ask about ocean data, ARGO floats, or marine research...",
        key="user_message",
        label_visibility="collapsed"
    )

with col2:
    send_button = st.button("➤", key="send_btn", help="Send message")

st.markdown('</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

# Handle message sending
if send_button and user_input.strip():
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Show typing indicator
    typing_placeholder = st.empty()
    typing_placeholder.markdown("""
    <div class="typing">
        <i class="fas fa-water" style="color: #00d4aa;"></i>
        <span>FloatChat is thinking</span>
        <div class="typing-dots">
            <div class="typing-dot"></div>
            <div class="typing-dot"></div>
            <div class="typing-dot"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Get AI response using Mistral
    try:
        response = st.session_state.chat_engine.process_query(user_input)
        ai_response = response.get('text', 'I can help you explore ARGO ocean data!')
    except Exception as e:
        ai_response = "I'm here to help you explore ARGO ocean data! I can assist with queries about temperature, salinity, BGC parameters, and float trajectories. What would you like to know?"
    
    # Clear typing indicator
    typing_placeholder.empty()
    
    # Add AI response
    st.session_state.messages.append({"role": "assistant", "content": ai_response})
    
    # Rerun to update display
    st.rerun()

# Handle Enter key press
if user_input and st.session_state.get('last_input') != user_input:
    st.session_state.last_input = user_input