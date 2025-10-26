import streamlit as st
import streamlit.components.v1 as components
from models.chat_engine import ChatEngine

# Page configuration
st.set_page_config(
    page_title="FloatChat - Ocean AI",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize session state
if 'chat_engine' not in st.session_state:
    st.session_state.chat_engine = ChatEngine()
if 'messages' not in st.session_state:
    st.session_state.messages = []

# Create the HTML interface directly
html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>FloatChat - Ocean AI</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            color: white;
        }}
        
        .chat-container {{
            width: 90%;
            max-width: 800px;
            height: 90vh;
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(20px);
            border-radius: 20px;
            border: 1px solid rgba(255, 255, 255, 0.2);
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }}
        
        .header {{
            padding: 20px;
            text-align: center;
            border-bottom: 1px solid rgba(255, 255, 255, 0.2);
            background: rgba(255, 255, 255, 0.05);
        }}
        
        .logo {{
            font-size: 2.5rem;
            font-weight: 300;
            margin-bottom: 10px;
            background: linear-gradient(45deg, #00d4aa, #00a8ff);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        
        .subtitle {{
            color: rgba(255, 255, 255, 0.8);
            font-size: 1rem;
            margin-bottom: 10px;
        }}
        
        .model-badge {{
            background: linear-gradient(45deg, #00d4aa, #00a8ff);
            padding: 5px 15px;
            border-radius: 15px;
            font-size: 0.8rem;
            font-weight: 600;
            display: inline-block;
        }}
        
        .messages {{
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            display: flex;
            flex-direction: column;
            gap: 15px;
        }}
        
        .welcome {{
            text-align: center;
            padding: 40px 20px;
        }}
        
        .welcome h2 {{
            font-size: 2rem;
            font-weight: 300;
            margin-bottom: 15px;
            color: rgba(255, 255, 255, 0.9);
        }}
        
        .welcome p {{
            font-size: 1.1rem;
            color: rgba(255, 255, 255, 0.7);
            margin-bottom: 30px;
            line-height: 1.6;
        }}
        
        .examples {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }}
        
        .example {{
            background: rgba(255, 255, 255, 0.1);
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-radius: 12px;
            padding: 15px;
            cursor: pointer;
            transition: all 0.3s ease;
            text-align: left;
        }}
        
        .example:hover {{
            background: rgba(255, 255, 255, 0.2);
            transform: translateY(-2px);
        }}
        
        .message {{
            display: flex;
            align-items: flex-start;
            gap: 12px;
            max-width: 85%;
        }}
        
        .user-message {{
            align-self: flex-end;
            flex-direction: row-reverse;
        }}
        
        .avatar {{
            width: 36px;
            height: 36px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 16px;
            flex-shrink: 0;
        }}
        
        .user-avatar {{
            background: linear-gradient(45deg, #667eea, #764ba2);
        }}
        
        .ai-avatar {{
            background: linear-gradient(45deg, #00d4aa, #00a8ff);
        }}
        
        .message-content {{
            padding: 12px 18px;
            border-radius: 18px;
            line-height: 1.5;
            font-size: 15px;
        }}
        
        .user-message .message-content {{
            background: rgba(102, 126, 234, 0.3);
            border: 1px solid rgba(102, 126, 234, 0.4);
        }}
        
        .ai-message .message-content {{
            background: rgba(255, 255, 255, 0.15);
            border: 1px solid rgba(255, 255, 255, 0.25);
        }}
        
        .input-area {{
            padding: 20px;
            border-top: 1px solid rgba(255, 255, 255, 0.2);
            background: rgba(255, 255, 255, 0.05);
        }}
        
        .input-wrapper {{
            position: relative;
            display: flex;
            align-items: center;
        }}
        
        .input-field {{
            flex: 1;
            background: rgba(255, 255, 255, 0.15);
            border: 1px solid rgba(255, 255, 255, 0.3);
            border-radius: 25px;
            padding: 15px 60px 15px 20px;
            color: white;
            font-size: 16px;
            outline: none;
            transition: all 0.3s ease;
        }}
        
        .input-field:focus {{
            border-color: rgba(0, 212, 170, 0.6);
            box-shadow: 0 0 0 3px rgba(0, 212, 170, 0.2);
        }}
        
        .input-field::placeholder {{
            color: rgba(255, 255, 255, 0.6);
        }}
        
        .send-btn {{
            position: absolute;
            right: 8px;
            background: linear-gradient(45deg, #00d4aa, #00a8ff);
            border: none;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 16px;
            cursor: pointer;
            transition: all 0.2s ease;
        }}
        
        .send-btn:hover {{
            transform: scale(1.05);
            box-shadow: 0 4px 15px rgba(0, 212, 170, 0.4);
        }}
        
        .typing {{
            display: flex;
            align-items: center;
            gap: 8px;
            padding: 12px 18px;
            background: rgba(255, 255, 255, 0.1);
            border-radius: 18px;
            color: rgba(255, 255, 255, 0.7);
            font-size: 14px;
        }}
        
        .typing-dots {{
            display: flex;
            gap: 4px;
        }}
        
        .typing-dot {{
            width: 6px;
            height: 6px;
            background: rgba(255, 255, 255, 0.6);
            border-radius: 50%;
            animation: typing 1.4s infinite ease-in-out;
        }}
        
        .typing-dot:nth-child(1) {{ animation-delay: 0s; }}
        .typing-dot:nth-child(2) {{ animation-delay: 0.2s; }}
        .typing-dot:nth-child(3) {{ animation-delay: 0.4s; }}
        
        @keyframes typing {{
            0%, 60%, 100% {{ transform: translateY(0); opacity: 0.4; }}
            30% {{ transform: translateY(-8px); opacity: 1; }}
        }}
        
        @media (max-width: 768px) {{
            .chat-container {{
                width: 95%;
                height: 95vh;
            }}
            
            .logo {{
                font-size: 2rem;
            }}
            
            .examples {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
</head>
<body>
    <div class="chat-container">
        <div class="header">
            <div class="logo">🌊 FloatChat</div>
            <div class="subtitle">AI-Powered ARGO Ocean Data Discovery</div>
            <div class="model-badge">Powered by Mistral 7B</div>
        </div>
        
        <div class="messages" id="messages">
            <div class="welcome" id="welcome">
                <h2>Welcome to FloatChat</h2>
                <p>Ask me anything about oceanographic data, ARGO floats, temperature profiles, salinity measurements, and marine research. I'm here to help you explore the depths of ocean science!</p>
                
                <div class="examples">
                    <div class="example" onclick="sendExample('Show me salinity profiles near the equator in March 2023')">
                        <strong>🌊 Show me salinity profiles near the equator in March 2023</strong>
                    </div>
                    <div class="example" onclick="sendExample('Compare BGC parameters in the Arabian Sea')">
                        <strong>📊 Compare BGC parameters in the Arabian Sea</strong>
                    </div>
                    <div class="example" onclick="sendExample('Find nearest ARGO floats to coordinates 15°N, 68°E')">
                        <strong>🎯 Find nearest ARGO floats to coordinates 15°N, 68°E</strong>
                    </div>
                    <div class="example" onclick="sendExample('Visualize temperature-depth profiles')">
                        <strong>📈 Visualize temperature-depth profiles</strong>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="input-area">
            <div class="input-wrapper">
                <input type="text" class="input-field" id="messageInput" placeholder="Ask about ocean data, ARGO floats, or marine research..." onkeypress="handleKeyPress(event)">
                <button class="send-btn" onclick="sendMessage()">
                    <i class="fas fa-paper-plane"></i>
                </button>
            </div>
        </div>
    </div>

    <script>
        let messages = {str(st.session_state.messages)};
        
        function displayMessages() {{
            const messagesDiv = document.getElementById('messages');
            const welcomeDiv = document.getElementById('welcome');
            
            if (messages.length === 0) {{
                welcomeDiv.style.display = 'block';
                return;
            }}
            
            welcomeDiv.style.display = 'none';
            messagesDiv.innerHTML = '';
            
            messages.forEach(msg => {{
                const messageDiv = document.createElement('div');
                messageDiv.className = msg.role === 'user' ? 'message user-message' : 'message ai-message';
                
                messageDiv.innerHTML = `
                    <div class="avatar ${{msg.role === 'user' ? 'user-avatar' : 'ai-avatar'}}">
                        <i class="fas fa-${{msg.role === 'user' ? 'user' : 'water'}}"></i>
                    </div>
                    <div class="message-content">${{msg.content}}</div>
                `;
                
                messagesDiv.appendChild(messageDiv);
            }});
            
            messagesDiv.scrollTop = messagesDiv.scrollHeight;
        }}
        
        function sendMessage() {{
            const input = document.getElementById('messageInput');
            const message = input.value.trim();
            
            if (!message) return;
            
            // Add user message
            messages.push({{role: 'user', content: message}});
            displayMessages();
            
            // Show typing indicator
            showTyping();
            
            // Send to Streamlit backend
            window.parent.postMessage({{
                type: 'streamlit:setComponentValue',
                key: 'user_message',
                value: message
            }}, '*');
            
            input.value = '';
        }}
        
        function sendExample(text) {{
            document.getElementById('messageInput').value = text;
            sendMessage();
        }}
        
        function handleKeyPress(event) {{
            if (event.key === 'Enter') {{
                sendMessage();
            }}
        }}
        
        function showTyping() {{
            const messagesDiv = document.getElementById('messages');
            const typingDiv = document.createElement('div');
            typingDiv.className = 'message ai-message';
            typingDiv.id = 'typing-indicator';
            typingDiv.innerHTML = `
                <div class="avatar ai-avatar">
                    <i class="fas fa-water"></i>
                </div>
                <div class="typing">
                    <span>FloatChat is thinking</span>
                    <div class="typing-dots">
                        <div class="typing-dot"></div>
                        <div class="typing-dot"></div>
                        <div class="typing-dot"></div>
                    </div>
                </div>
            `;
            messagesDiv.appendChild(typingDiv);
            messagesDiv.scrollTop = messagesDiv.scrollHeight;
        }}
        
        function addAIResponse(response) {{
            // Remove typing indicator
            const typingIndicator = document.getElementById('typing-indicator');
            if (typingIndicator) {{
                typingIndicator.remove();
            }}
            
            // Add AI response
            messages.push({{role: 'assistant', content: response}});
            displayMessages();
        }}
        
        // Initialize
        displayMessages();
        
        // Listen for messages from Streamlit
        window.addEventListener('message', function(event) {{
            if (event.data.type === 'ai_response') {{
                addAIResponse(event.data.response);
            }}
        }});
    </script>
</body>
</html>
"""

# Display the HTML interface
components.html(html_content, height=800, scrolling=False)

# Create a simple input form for backend processing
with st.form(key="hidden_form", clear_on_submit=True):
    user_input = st.text_input("", key="hidden_input", label_visibility="collapsed")
    submit = st.form_submit_button("Send", key="hidden_submit")

# Handle message processing
if submit and user_input:
    # Add user message to session state
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Process with Mistral AI
    try:
        with st.spinner("Processing..."):
            response = st.session_state.chat_engine.process_query(user_input)
            ai_response = response.get('text', 'I can help you explore ARGO ocean data!')
    except Exception as e:
        ai_response = f"I'm here to help you explore ARGO ocean data! I can assist with queries about temperature, salinity, BGC parameters, and float trajectories. Error: {str(e)}"
    
    # Add AI response to session state
    st.session_state.messages.append({"role": "assistant", "content": ai_response})
    
    # Rerun to update the display
    st.rerun()

# Display current messages in a hidden div for JavaScript to read
if st.session_state.messages:
    st.markdown(f"""
    <div id="streamlit-messages" style="display: none;">
        {str(st.session_state.messages)}
    </div>
    <script>
        // Update messages in the HTML interface
        const messagesData = {str(st.session_state.messages)};
        if (window.updateMessages) {{
            window.updateMessages(messagesData);
        }}
    </script>
    """, unsafe_allow_html=True)