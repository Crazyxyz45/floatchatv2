import streamlit as st
from models.chat_engine import ChatEngine

# Page configuration
st.set_page_config(
    page_title="FloatChat - Ocean AI",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'chat_engine' not in st.session_state:
    st.session_state.chat_engine = ChatEngine()
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'chat_id' not in st.session_state:
    st.session_state.chat_id = 0

# Function to start new chat
def new_chat():
    st.session_state.messages = []
    st.session_state.chat_id += 1

# Beautiful Figma-inspired CSS with attractive colors
st.markdown("""
<style>
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stDeployButton {display: none;}
    
    /* Modern animated gradient background */
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 25%, #f093fb 50%, #f5576c 75%, #4facfe 100%);
        background-size: 400% 400%;
        animation: gradientShift 15s ease infinite;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Inter', sans-serif !important;
    }
    
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: rgba(255, 255, 255, 0.08) !important;
        backdrop-filter: blur(20px) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.12) !important;
    }
    
    /* Main content area */
    .main .block-container {
        padding: 1rem 2rem !important;
        max-width: 1200px !important;
        margin: 0 auto !important;
    }
    
    /* Logo and branding */
    .logo-section {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 20px;
        padding: 16px;
        background: rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.12);
    }
    
    .logo-icon {
        width: 40px;
        height: 40px;
        background: linear-gradient(135deg, #667eea, #764ba2);
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 20px;
        color: white;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
    }
    
    .logo-text {
        font-size: 24px;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea, #f093fb);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -0.5px;
    }
    
    /* Streamlit button styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea, #764ba2) !important;
        border: none !important;
        border-radius: 12px !important;
        color: white !important;
        padding: 12px 16px !important;
        font-weight: 600 !important;
        width: 100% !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3) !important;
        font-size: 14px !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 24px rgba(102, 126, 234, 0.4) !important;
        background: linear-gradient(135deg, #7c8ef0, #8a5bb8) !important;
    }
    
    /* Chat history styling */
    .history-section {
        margin-bottom: 24px;
    }
    
    .history-title {
        color: rgba(255, 255, 255, 0.6);
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 12px;
        padding: 0 4px;
    }
    
    .history-item {
        padding: 12px 16px;
        border-radius: 10px;
        color: rgba(255, 255, 255, 0.8);
        font-size: 14px;
        cursor: pointer;
        margin-bottom: 6px;
        transition: all 0.2s ease;
        display: flex;
        align-items: center;
        gap: 10px;
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.08);
    }
    
    .history-item:hover {
        background: rgba(255, 255, 255, 0.12);
        color: white;
        transform: translateX(4px);
        border-color: rgba(255, 255, 255, 0.2);
    }
    
    /* Header styling */
    .chat-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 20px 24px;
        margin: 20px 0 0 0;
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(20px);
        border-radius: 16px 16px 0 0;
        border: 1px solid rgba(255, 255, 255, 0.12);
        border-bottom: none;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
    }
    
    .chat-title {
        font-size: 24px;
        font-weight: 600;
        color: white;
        display: flex;
        align-items: center;
        gap: 12px;
        background: linear-gradient(135deg, #667eea, #f093fb);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .model-indicator {
        background: linear-gradient(135deg, #f093fb, #f5576c);
        padding: 8px 16px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        color: white;
        box-shadow: 0 2px 8px rgba(240, 147, 251, 0.3);
    }
    
    /* Main chat container */
    .chat-main-container {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(15px);
        border-radius: 0 0 20px 20px;
        margin: 0 0 20px 0;
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-top: none;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
        display: flex;
        flex-direction: column;
        min-height: 70vh;
        max-height: 80vh;
    }
    
    /* Messages area */
    .messages-area {
        flex: 1;
        overflow-y: auto;
        padding: 24px;
        display: flex;
        flex-direction: column;
        gap: 20px;
    }
    
    /* Welcome screen */
    .welcome-screen {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 40px 20px;
        height: 100%;
    }
    
    .welcome-title {
        font-size: 42px;
        font-weight: 300;
        margin-bottom: 16px;
        background: linear-gradient(135deg, #667eea, #f093fb, #f5576c);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-size: 200% 200%;
        animation: gradientText 3s ease infinite;
    }
    
    @keyframes gradientText {
        0%, 100% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
    }
    
    .welcome-subtitle {
        font-size: 16px;
        color: rgba(255, 255, 255, 0.7);
        margin-bottom: 32px;
        max-width: 500px;
        line-height: 1.6;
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
    
    /* Message bubbles */
    .message {
        display: flex;
        align-items: flex-start;
        gap: 12px;
        max-width: 75%;
        margin-bottom: 20px;
        animation: messageSlideIn 0.3s ease-out;
    }
    
    .user-message {
        align-self: flex-end;
        flex-direction: row-reverse;
    }
    
    .ai-message {
        align-self: flex-start;
    }
    
    .message-avatar {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 16px;
        flex-shrink: 0;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
    }
    
    .user-avatar {
        background: linear-gradient(135deg, #667eea, #764ba2);
    }
    
    .ai-avatar {
        background: linear-gradient(135deg, #f093fb, #f5576c);
    }
    
    .message-content {
        padding: 16px 20px;
        border-radius: 18px;
        line-height: 1.6;
        font-size: 15px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
        backdrop-filter: blur(10px);
        word-wrap: break-word;
    }
    
    .user-message .message-content {
        background: rgba(102, 126, 234, 0.25);
        border: 1px solid rgba(102, 126, 234, 0.4);
        color: white;
        border-radius: 18px 18px 4px 18px;
    }
    
    .ai-message .message-content {
        background: rgba(255, 255, 255, 0.15);
        border: 1px solid rgba(255, 255, 255, 0.25);
        color: white;
        border-radius: 18px 18px 18px 4px;
    }
    
    /* Input area */
    .input-area {
        padding: 20px 24px;
        border-top: 1px solid rgba(255, 255, 255, 0.1);
        background: rgba(255, 255, 255, 0.05);
        flex-shrink: 0;
    }
    
    /* Input styling */
    .stTextInput > div > div > input {
        background: rgba(255, 255, 255, 0.12) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 16px !important;
        color: white !important;
        padding: 16px 24px !important;
        font-size: 16px !important;
        backdrop-filter: blur(10px) !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: rgba(102, 126, 234, 0.6) !important;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.2) !important;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: rgba(255, 255, 255, 0.5) !important;
    }
    
    /* Send button styling */
    .send-button .stButton > button {
        background: linear-gradient(135deg, #667eea, #764ba2) !important;
        border: none !important;
        border-radius: 12px !important;
        color: white !important;
        padding: 16px 24px !important;
        font-size: 16px !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3) !important;
        transition: all 0.2s ease !important;
        width: 100% !important;
    }
    
    .send-button .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4) !important;
    }
    
    /* Scrollbar styling */
    .messages-area::-webkit-scrollbar {
        width: 6px;
    }
    
    .messages-area::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 3px;
    }
    
    .messages-area::-webkit-scrollbar-thumb {
        background: rgba(255, 255, 255, 0.2);
        border-radius: 3px;
    }
    
    .messages-area::-webkit-scrollbar-thumb:hover {
        background: rgba(255, 255, 255, 0.3);
    }
    
    /* Animation for smooth message appearance */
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
    
    /* Responsive design */
    @media (max-width: 768px) {
        .chat-main-container {
            min-height: 60vh;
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
    
    st.markdown("---")
    
    # Chat history
    st.markdown("""
    <div class="history-section">
        <div class="history-title">Today</div>
        <div class="history-item">
            <i class="fas fa-message"></i>
            <span>Salinity profiles near equator</span>
        </div>
        <div class="history-item">
            <i class="fas fa-message"></i>
            <span>BGC parameters comparison</span>
        </div>
    </div>
    
    <div class="history-section">
        <div class="history-title">Previous 7 days</div>
        <div class="history-item">
            <i class="fas fa-message"></i>
            <span>Temperature data analysis</span>
        </div>
        <div class="history-item">
            <i class="fas fa-message"></i>
            <span>ARGO float trajectories</span>
        </div>
        <div class="history-item">
            <i class="fas fa-message"></i>
            <span>Indian Ocean data March 2023</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Header section
st.markdown("""
<div class="chat-header">
    <div class="chat-title">
        <i class="fas fa-water"></i>
        <span>FloatChat</span>
    </div>
    <div class="model-indicator">Mistral 7B</div>
</div>
""", unsafe_allow_html=True)

# Main chat container with unified glassmorphism
st.markdown('<div class="chat-main-container">', unsafe_allow_html=True)

# Messages area
st.markdown('<div class="messages-area">', unsafe_allow_html=True)

if not st.session_state.messages:
    st.markdown("""
    <div class="welcome-screen">
        <h1 class="welcome-title">Welcome to FloatChat</h1>
        <p class="welcome-subtitle">
            Explore the depths of oceanographic data with AI. Ask questions about ARGO floats, 
            temperature profiles, salinity measurements, and marine ecosystems.
        </p>
        
        <div class="example-cards">
            <div class="example-card">
                <h3>🌊 Ocean Profiles</h3>
                <p>Show me salinity profiles near the equator in March 2023</p>
            </div>
            
            <div class="example-card">
                <h3>📊 Data Analysis</h3>
                <p>Compare BGC parameters in the Arabian Sea for the last 6 months</p>
            </div>
            
            <div class="example-card">
                <h3>🎯 Location Search</h3>
                <p>What are the nearest ARGO floats to coordinates 15°N, 68°E?</p>
            </div>
            
            <div class="example-card">
                <h3>📈 Visualization</h3>
                <p>Visualize temperature-depth profiles from float 2902743</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
else:
    # Display messages properly rendered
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

st.markdown('</div>', unsafe_allow_html=True)  # Close messages area

# Input area inside the same container
st.markdown('<div class="input-area">', unsafe_allow_html=True)

# Create input form
with st.form(key="chat_form", clear_on_submit=True):
    col1, col2 = st.columns([4, 1])
    
    with col1:
        user_input = st.text_input(
            "",
            placeholder="Ask about ocean data, ARGO floats, or marine research...",
            key="user_message",
            label_visibility="collapsed"
        )
    
    with col2:
        st.markdown('<div class="send-button">', unsafe_allow_html=True)
        send_button = st.form_submit_button("🚀 Send", help="Send message")
        st.markdown('</div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)  # Close input area
st.markdown('</div>', unsafe_allow_html=True)  # Close main container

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