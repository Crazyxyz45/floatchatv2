# FloatChat - Complete Technical Documentation

## Table of Contents
1. [System Architecture](#system-architecture)
2. [API Integration](#api-integration)
3. [User Interface Design](#user-interface-design)
4. [Chat Engine Implementation](#chat-engine-implementation)
5. [Data Processing](#data-processing)
6. [Error Handling](#error-handling)
7. [Performance Optimization](#performance-optimization)
8. [Deployment Guide](#deployment-guide)
9. [Troubleshooting](#troubleshooting)
10. [Future Enhancements](#future-enhancements)

---

## System Architecture

### Overview
FloatChat implements a dual-API architecture that combines real-time ocean data retrieval with AI-powered natural language processing.

```
┌─────────────────────────────────────────────────────────────┐
│                    FloatChat System                         │
├─────────────────────────────────────────────────────────────┤
│  Frontend Layer (Streamlit + CSS)                          │
│  ┌─────────────────┐  ┌─────────────────┐                 │
│  │   UI Components │  │  State Management│                 │
│  │   - Chat Interface│  │  - Session Store │                │
│  │   - Message Display│ │  - History Mgmt  │                │
│  │   - Input Handling │ │  - Context Cache │                │
│  └─────────────────┘  └─────────────────┘                 │
├─────────────────────────────────────────────────────────────┤
│  Application Layer (Python)                                │
│  ┌─────────────────────────────────────────────────────────┐│
│  │              Final Chat Engine                          ││
│  │  ┌─────────────────┐    ┌─────────────────┐            ││
│  │  │  Query Processor│    │ Response Builder │            ││
│  │  │  - Parse Intent │    │ - Format Output  │            ││
│  │  │  - Extract Params│   │ - Add Context   │            ││
│  │  │  - Route Request │    │ - Error Handling│            ││
│  │  └─────────────────┘    └─────────────────┘            ││
│  └─────────────────────────────────────────────────────────┘│
├─────────────────────────────────────────────────────────────┤
│  External APIs                                              │
│  ┌─────────────────┐    ┌─────────────────┐                │
│  │   Argovis API   │    │   Mistral AI    │                │
│  │   - Ocean Data  │    │   - NLP Engine  │                │
│  │   - Real-time   │    │   - Context AI  │                │
│  │   - Global ARGO │    │   - Expert Resp │                │
│  └─────────────────┘    └─────────────────┘                │
└─────────────────────────────────────────────────────────────┘
```

### Core Components

#### 1. Frontend Layer (`app_figma.py`)
- **Streamlit Framework**: Web application foundation
- **Professional UI**: Glassmorphism design with CSS3
- **State Management**: Session-based conversation tracking
- **Responsive Design**: Mobile and desktop compatibility

#### 2. Chat Engine (`models/final_chat_engine.py`)
- **Dual API Integration**: Coordinates Argovis and Mistral AI
- **Query Processing**: Natural language understanding
- **Data Enhancement**: Combines ocean data with AI insights
- **Error Recovery**: Robust failure handling

#### 3. Data Layer
- **Argovis Client**: Real-time ocean data retrieval
- **Data Processing**: Statistical analysis and summarization
- **Context Management**: Conversation memory and history

---

## API Integration

### Argovis API Integration

#### Configuration
```python
# API Credentials
argovis_api_key = "7b22aad973cc41a0bcf64bbbf80a09cf975d8bed"
argovis_base_url = "https://argovis-api.colorado.edu"

# Headers Setup
headers = {
    "x-argokey": argovis_api_key,
    "Content-Type": "application/json"
}
```

#### Query Parameters
The system automatically builds API parameters based on user queries:

```python
def _build_argovis_params(self, query: str) -> Dict[str, Any]:
    params = {'limit': 50}
    
    # Time Range Processing
    if 'recent' in query or 'latest' in query:
        start_date = end_date - timedelta(days=7)
    elif 'last week' in query:
        start_date = end_date - timedelta(days=7)
    elif 'last month' in query:
        start_date = end_date - timedelta(days=30)
    
    # Geographic Constraints
    coords = self._extract_coordinates(query)
    if coords:
        lat, lon = coords
        polygon = [[lon-2, lat-2], [lon+2, lat-2], 
                  [lon+2, lat+2], [lon-2, lat+2], [lon-2, lat-2]]
        params['polygon'] = json.dumps(polygon)
    
    return params
```

#### Data Processing Pipeline
1. **Raw Data Retrieval**: JSON response from Argovis API
2. **Data Extraction**: Temperature, salinity, pressure measurements
3. **Statistical Analysis**: Min, max, average calculations
4. **Geographic Processing**: Coordinate bounds and platform tracking
5. **Summary Generation**: Structured data summary for AI processing

### Mistral AI Integration

#### Configuration
```python
# Mistral AI via OpenRouter
mistral_api_key = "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"
mistral_base_url = "https://openrouter.ai/api/v1"
mistral_model = "mistralai/mistral-7b-instruct"
```

#### Prompt Engineering
The system creates enhanced prompts that combine:
- User query
- Live ocean data from Argovis
- Conversation context
- Oceanographic expertise instructions

```python
def _create_enhanced_prompt(self, query: str, ocean_data: Dict, context: str) -> str:
    base_prompt = f"""You are FloatChat, an expert oceanographer AI assistant with access to live ARGO float data.

User Query: {query}

Live Ocean Data from Argovis API:
- Total profiles found: {data.get('total_profiles', 0)}
- Temperature range: {temp['min']}°C to {temp['max']}°C
- Salinity range: {sal['min']} to {sal['max']} PSU
- Depth range: {depth['min']}m to {depth['max']}m

Please provide a comprehensive, educational response about this ocean data."""
    
    return base_prompt
```

---

## User Interface Design

### Design Philosophy
FloatChat implements a **Figma-inspired professional interface** with:
- **Glassmorphism Effects**: Translucent elements with backdrop blur
- **Gradient Animations**: Dynamic background color transitions
- **ChatGPT-Style Layout**: Fixed input at bottom, scrollable messages
- **Responsive Design**: Seamless mobile and desktop experience

### CSS Architecture

#### Color Scheme
```css
/* Primary Gradient */
background: linear-gradient(135deg, #1e3c72 0%, #2a5298 25%, #667eea 50%, #764ba2 75%, #f093fb 100%);

/* Glassmorphism Elements */
background: rgba(255, 255, 255, 0.12);
backdrop-filter: blur(25px);
border: 1px solid rgba(255, 255, 255, 0.2);
```

#### Layout Structure
```css
/* ChatGPT-Style Layout */
.main .block-container {
    padding: 0 !important;
    margin: 0 !important;
    max-width: 100% !important;
    height: 100vh !important;
    display: flex !important;
    flex-direction: column !important;
}

/* Fixed Input at Bottom */
.input-section {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    padding: 25px;
    background: linear-gradient(to top, rgba(30, 60, 114, 0.25) 0%, transparent 100%);
    backdrop-filter: blur(25px);
    z-index: 1000;
}
```

### Component Styling

#### Message Bubbles
```css
.message-content {
    padding: 20px 24px;
    border-radius: 20px;
    backdrop-filter: blur(15px);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
}

.user-message .message-content {
    background: rgba(102, 126, 234, 0.2);
    border-radius: 20px 20px 6px 20px;
}

.ai-message .message-content {
    background: rgba(255, 255, 255, 0.12);
    border-radius: 20px 20px 20px 6px;
}
```

#### Interactive Elements
```css
.stButton > button {
    background: linear-gradient(135deg, #667eea, #764ba2) !important;
    border-radius: 14px !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.3) !important;
}

.stButton > button:hover {
    transform: translateY(-3px) !important;
    box-shadow: 0 12px 32px rgba(102, 126, 234, 0.4) !important;
}
```

### Responsive Design
```css
@media (max-width: 768px) {
    .welcome-title {
        font-size: 28px;
    }
    
    .message {
        max-width: 90%;
    }
    
    .input-area {
        padding: 16px;
    }
}
```

---

## Chat Engine Implementation

### FinalChatEngine Class Structure

```python
class FinalChatEngine:
    """
    Final chat engine with clear separation:
    - Mistral AI for LLM responses
    - Argovis API for ocean data
    """
    
    def __init__(self):
        # API Configuration
        self.mistral_api_key = "..."
        self.argovis_api_key = "..."
        
        # Session Setup
        self.argovis_session = requests.Session()
        self.logger = logging.getLogger(__name__)
    
    def process_query(self, user_query: str, conversation_context: str = "") -> Dict[str, Any]:
        """Main query processing with dual API approach"""
        
        # Step 1: Get live ocean data from Argovis
        ocean_data = self._get_argovis_data(user_query)
        
        # Step 2: Create enhanced prompt with ocean data
        enhanced_prompt = self._create_enhanced_prompt(user_query, ocean_data, conversation_context)
        
        # Step 3: Get AI response from Mistral
        ai_response = self._get_mistral_response(enhanced_prompt)
        
        return {
            'text': ai_response,
            'ocean_data': ocean_data,
            'data_source': 'argovis_api + mistral_ai',
            'timestamp': datetime.now().isoformat(),
            'success': True
        }
```

### Query Processing Pipeline

#### 1. Natural Language Understanding
```python
def _extract_coordinates(self, query: str) -> Optional[tuple]:
    """Extract coordinates from query"""
    patterns = [
        r'(-?\d+\.?\d*)[°\s]*[ns]?\s*,?\s*(-?\d+\.?\d*)[°\s]*[ew]?',
        r'lat(?:itude)?\s*[:\s]\s*(-?\d+\.?\d*)\s*,?\s*lon(?:gitude)?\s*[:\s]\s*(-?\d+\.?\d*)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, query.lower())
        if match:
            lat, lon = float(match.group(1)), float(match.group(2))
            if -90 <= lat <= 90 and -180 <= lon <= 180:
                return (lat, lon)
    return None
```

#### 2. Geographic Region Processing
```python
def _get_region_bounds(self, query: str) -> Optional[Dict]:
    """Get bounds for named regions"""
    regions = {
        'indian ocean': {'lat_min': -40, 'lat_max': 30, 'lon_min': 20, 'lon_max': 120},
        'pacific ocean': {'lat_min': -60, 'lat_max': 60, 'lon_min': 120, 'lon_max': -70},
        'atlantic ocean': {'lat_min': -60, 'lat_max': 70, 'lon_min': -80, 'lon_max': 20},
        'arabian sea': {'lat_min': 0, 'lat_max': 30, 'lon_min': 50, 'lon_max': 80},
        'bay of bengal': {'lat_min': 5, 'lat_max': 25, 'lon_min': 80, 'lon_max': 100}
    }
    
    for region_name, bounds in regions.items():
        if region_name in query:
            return bounds
    return None
```

#### 3. Temporal Analysis
```python
def _build_argovis_params(self, query: str) -> Dict[str, Any]:
    """Build Argovis API parameters from query"""
    params = {'limit': 50}
    
    # Time range processing
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)  # Default
    
    if 'recent' in query or 'latest' in query:
        start_date = end_date - timedelta(days=7)
    elif 'last week' in query:
        start_date = end_date - timedelta(days=7)
    elif 'last month' in query:
        start_date = end_date - timedelta(days=30)
    
    params['startDate'] = start_date.strftime('%Y-%m-%dT%H:%M:%S.%fZ')
    params['endDate'] = end_date.strftime('%Y-%m-%dT%H:%M:%S.%fZ')
    
    return params
```

---

## Data Processing

### Ocean Data Analysis

#### Statistical Processing
```python
def _process_argovis_response(self, raw_data: List[Dict], query: str) -> Dict[str, Any]:
    """Process raw Argovis data into structured format"""
    
    temperatures = []
    salinities = []
    pressures = []
    platforms = set()
    locations = []
    dates = []
    
    for profile in raw_data:
        # Extract measurements
        for measurement in profile.get('measurements', []):
            if measurement.get('temp') is not None:
                temperatures.append(measurement['temp'])
            if measurement.get('psal') is not None:
                salinities.append(measurement['psal'])
            if measurement.get('pres') is not None:
                pressures.append(measurement['pres'])
    
    # Generate statistics
    summary = {
        'total_profiles': len(raw_data),
        'unique_platforms': len(platforms),
        'measurement_counts': {
            'temperature': len(temperatures),
            'salinity': len(salinities),
            'pressure': len(pressures)
        }
    }
    
    if temperatures:
        summary['temperature_stats'] = {
            'min': round(min(temperatures), 2),
            'max': round(max(temperatures), 2),
            'avg': round(sum(temperatures) / len(temperatures), 2)
        }
    
    return summary
```

#### Geographic Analysis
```python
if locations:
    summary['geographic_bounds'] = {
        'lat_min': round(min(loc['lat'] for loc in locations), 3),
        'lat_max': round(max(loc['lat'] for loc in locations), 3),
        'lon_min': round(min(loc['lon'] for loc in locations), 3),
        'lon_max': round(max(loc['lon'] for loc in locations), 3)
    }
```

### Conversation Management

#### Session State Management
```python
# Initialize session state
if 'final_chat_engine' not in st.session_state:
    st.session_state.final_chat_engine = FinalChatEngine()
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'chat_id' not in st.session_state:
    st.session_state.chat_id = int(time.time() * 1000)
```

#### Chat History Management
```python
def new_chat():
    """Start new chat and save current conversation"""
    if st.session_state.messages:
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        
        conversation_summary = {
            'id': st.session_state.chat_id,
            'messages': st.session_state.messages.copy(),
            'timestamp': st.session_state.get('chat_timestamp', 'Recent'),
            'title': generate_chat_title(st.session_state.messages)
        }
        st.session_state.chat_history.append(conversation_summary)
    
    # Reset for new conversation
    st.session_state.messages = []
    st.session_state.chat_id = int(time.time() * 1000)
```

---

## Error Handling

### API Error Management

#### Argovis API Errors
```python
def _get_argovis_data(self, query: str) -> Dict[str, Any]:
    try:
        response = self.argovis_session.get(url, params=params, timeout=30)
        response.raise_for_status()
        
        raw_data = response.json()
        if raw_data:
            processed_data = self._process_argovis_response(raw_data, query_lower)
            return {'success': True, 'data': processed_data}
        else:
            return {'success': False, 'message': 'No ocean data found for your query'}
            
    except requests.exceptions.Timeout:
        return {'success': False, 'error': 'API request timed out'}
    except requests.exceptions.ConnectionError:
        return {'success': False, 'error': 'Connection error to Argovis API'}
    except Exception as e:
        return {'success': False, 'error': str(e)}
```

#### Mistral AI Error Handling
```python
def _get_mistral_response(self, prompt: str) -> str:
    try:
        response = requests.post(
            f"{self.mistral_base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return result["choices"][0]["message"]["content"]
        else:
            return "I have access to live ocean data but my AI processing is temporarily unavailable."
            
    except requests.exceptions.Timeout:
        return "The AI service is taking longer than usual to respond. Please try again."
    except requests.exceptions.ConnectionError:
        return "I'm having trouble connecting to the AI service."
    except Exception as e:
        return f"I encountered an unexpected error: {str(e)}"
```

### User Interface Error Handling

#### Input Validation
```python
# Prevent empty queries
if user_input and user_input.strip():
    # Process query
    with st.spinner("🌊 Analyzing ocean data..."):
        response = st.session_state.final_chat_engine.process_query(
            user_input, 
            conversation_context
        )
else:
    st.warning("Please enter a question about ocean data.")
```

#### State Recovery
```python
# Ensure session state integrity
if 'processing_response' not in st.session_state:
    st.session_state.processing_response = False

# Reset processing flag on errors
if error_occurred:
    st.session_state.processing_response = False
```

---

## Performance Optimization

### API Optimization

#### Request Optimization
```python
# Session reuse for Argovis API
self.argovis_session = requests.Session()
self.argovis_session.headers.update(self.argovis_headers)

# Timeout management
response = self.argovis_session.get(url, params=params, timeout=30)
```

#### Data Limiting
```python
# Limit API responses to prevent overload
params = {'limit': 50}  # Reasonable limit for real-time processing

# Keep only recent chat history
if len(st.session_state.chat_history) > 20:
    st.session_state.chat_history = st.session_state.chat_history[-20:]
```

### UI Performance

#### Efficient Rendering
```python
# Conditional rendering for large message lists
if len(st.session_state.messages) > 100:
    # Show only recent messages
    recent_messages = st.session_state.messages[-50:]
else:
    recent_messages = st.session_state.messages
```

#### State Management
```python
# Efficient state updates
if 'chat_counter' not in st.session_state:
    st.session_state.chat_counter = 0

# Unique keys for dynamic components
unique_key = f"load_chat_{chat['id']}_{i}_{st.session_state.chat_counter}"
```

### Memory Management

#### Conversation Cleanup
```python
def clear_chat_history():
    """Clear chat history to free memory"""
    if 'chat_history' in st.session_state:
        st.session_state.chat_history = []
    st.session_state.messages = []
    st.session_state.processing_response = False
```

---

## Deployment Guide

### Local Development Setup

#### 1. Environment Preparation
```bash
# Clone repository
git clone https://github.com/your-username/floatchat.git
cd floatchat

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### 2. Configuration
```bash
# No additional configuration needed
# APIs are pre-configured with working keys
```

#### 3. Run Application
```bash
# Start Streamlit server
streamlit run app_figma.py

# Access application
# Open browser to http://localhost:8501
```

### Production Deployment

#### Streamlit Cloud Deployment
1. **Push to GitHub**: Ensure code is in GitHub repository
2. **Connect Streamlit Cloud**: Link GitHub account to Streamlit Cloud
3. **Deploy**: Select repository and `app_figma.py` as main file
4. **Configure**: Set any environment variables if needed

#### Docker Deployment
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app_figma.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

#### Heroku Deployment
```bash
# Create Procfile
echo "web: streamlit run app_figma.py --server.port=$PORT --server.address=0.0.0.0" > Procfile

# Deploy to Heroku
heroku create floatchat-app
git push heroku main
```

### Environment Variables
```bash
# Optional environment variables for production
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=0.0.0.0
STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
```

---

## Troubleshooting

### Common Issues

#### 1. API Connection Errors
**Problem**: "Connection error to Argovis API"
**Solution**:
```python
# Check internet connection
# Verify API endpoint accessibility
# Check firewall settings
```

#### 2. Streamlit Port Issues
**Problem**: "Port 8501 is already in use"
**Solution**:
```bash
# Use different port
streamlit run app_figma.py --server.port 8502

# Or kill existing process
lsof -ti:8501 | xargs kill -9
```

#### 3. Memory Issues
**Problem**: Application becomes slow with long conversations
**Solution**:
```python
# Clear chat history regularly
if len(st.session_state.messages) > 100:
    st.session_state.messages = st.session_state.messages[-50:]
```

#### 4. CSS Not Loading
**Problem**: UI appears unstyled
**Solution**:
```python
# Ensure CSS is properly embedded
st.markdown(css_content, unsafe_allow_html=True)

# Check for CSS syntax errors
# Verify Font Awesome CDN accessibility
```

### Debug Mode

#### Enable Logging
```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Add debug prints
self.logger.debug(f"Processing query: {user_query}")
self.logger.debug(f"API response: {response.status_code}")
```

#### Streamlit Debug
```bash
# Run with debug logging
streamlit run app_figma.py --logger.level=debug

# Check browser console for JavaScript errors
# Use browser developer tools for CSS debugging
```

### Performance Monitoring

#### API Response Times
```python
import time

start_time = time.time()
response = self.argovis_session.get(url, params=params)
end_time = time.time()

self.logger.info(f"API response time: {end_time - start_time:.2f}s")
```

#### Memory Usage
```python
import psutil
import os

process = psutil.Process(os.getpid())
memory_usage = process.memory_info().rss / 1024 / 1024  # MB
self.logger.info(f"Memory usage: {memory_usage:.2f} MB")
```

---

## Future Enhancements

### Planned Features

#### 1. Advanced Visualizations
- **Interactive Maps**: Plotly/Folium integration for geographic data
- **Depth Profiles**: Temperature-salinity-depth plots
- **Time Series**: Temporal analysis charts
- **3D Visualizations**: Ocean parameter distributions

#### 2. Enhanced AI Capabilities
- **Multi-modal AI**: Support for image and chart analysis
- **Specialized Models**: Ocean-specific AI training
- **Predictive Analytics**: Forecast ocean conditions
- **Anomaly Detection**: Identify unusual ocean patterns

#### 3. Data Source Expansion
- **Additional APIs**: NOAA, COPERNICUS, other ocean databases
- **Satellite Data**: Sea surface temperature, chlorophyll
- **Model Data**: Ocean circulation models, climate predictions
- **Historical Archives**: Long-term ocean datasets

#### 4. User Experience Improvements
- **User Accounts**: Personal dashboards and saved queries
- **Export Features**: Download data and visualizations
- **Collaboration**: Share findings and annotations
- **Mobile App**: Native mobile application

### Technical Roadmap

#### Phase 1: Core Enhancements (Q1 2024)
- [ ] Interactive visualization integration
- [ ] Advanced query parsing (dates, complex regions)
- [ ] Performance optimization for large datasets
- [ ] Enhanced error handling and user feedback

#### Phase 2: AI Advancement (Q2 2024)
- [ ] Custom oceanographic AI model training
- [ ] Multi-turn conversation improvements
- [ ] Predictive analytics capabilities
- [ ] Automated insight generation

#### Phase 3: Platform Expansion (Q3 2024)
- [ ] Additional data source integrations
- [ ] User account system
- [ ] Collaboration features
- [ ] API for third-party integrations

#### Phase 4: Scale & Deploy (Q4 2024)
- [ ] Production deployment optimization
- [ ] Mobile application development
- [ ] Enterprise features
- [ ] Global accessibility improvements

### Contributing Guidelines

#### Development Setup
```bash
# Fork repository
git fork https://github.com/original/floatchat.git

# Create feature branch
git checkout -b feature/new-visualization

# Make changes and test
python -m pytest tests/

# Submit pull request
git push origin feature/new-visualization
```

#### Code Standards
- **Python**: Follow PEP 8 style guidelines
- **Documentation**: Add docstrings to all functions
- **Testing**: Include unit tests for new features
- **Error Handling**: Implement robust error management

#### Review Process
1. **Code Review**: Peer review of all changes
2. **Testing**: Automated and manual testing
3. **Documentation**: Update relevant documentation
4. **Deployment**: Staged deployment process

---

## Conclusion

FloatChat represents a significant advancement in making oceanographic data accessible through natural language interfaces. The combination of real-time ARGO data, advanced AI capabilities, and professional user interface design creates a powerful tool for ocean science education, research, and public engagement.

The system's modular architecture allows for easy extension and customization, while the robust error handling and performance optimization ensure reliable operation in production environments.

For questions, contributions, or support, please refer to the project repository and community resources.

---

*This documentation is maintained by the FloatChat development team and is updated regularly to reflect the latest system capabilities and best practices.*