# FloatChat 🌊 - AI-Powered Ocean Data Explorer

> **An intelligent conversational interface for exploring live ARGO float oceanographic data using natural language queries and AI-powered insights.**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)](https://streamlit.io)
[![Argovis API](https://img.shields.io/badge/Argovis-API-green.svg)](https://argovis.colorado.edu)
[![Mistral AI](https://img.shields.io/badge/Mistral-AI-purple.svg)](https://mistral.ai)

## 🌊 Overview

FloatChat revolutionizes ocean data exploration by combining **live ARGO float data** from the Argovis API with **advanced AI capabilities** from Mistral AI. This creates an intelligent, conversational interface that makes complex oceanographic data accessible through natural language queries.

### Key Innovation
- **Real-time Data**: Direct integration with Argovis API for live ocean measurements
- **Dual AI System**: Combines ocean data retrieval with intelligent AI responses
- **Professional UI**: Figma-inspired glassmorphism design with ChatGPT-style interface
- **Conversation Memory**: Maintains context across chat sessions with history management

## ✨ Features

### 🤖 AI-Powered Intelligence
- **Natural Language Processing**: Ask questions about ocean data in plain English
- **Contextual Responses**: AI understands oceanographic concepts and provides expert insights
- **Conversation Memory**: Maintains chat history and context across sessions
- **Real-time Analysis**: Processes live ARGO float data with AI interpretation

### 🌐 Live Ocean Data
- **Argovis API Integration**: Direct access to global ARGO float network
- **Real-time Measurements**: Temperature, salinity, pressure, and location data
- **Geographic Queries**: Search by coordinates, regions, or platform IDs
- **Temporal Analysis**: Query data by date ranges and time periods

### 🎨 Professional Interface
- **Figma-Inspired Design**: Modern glassmorphism effects with gradient backgrounds
- **ChatGPT-Style Layout**: Fixed input at bottom with scrollable message area
- **Responsive Design**: Works seamlessly on desktop and mobile devices
- **Interactive Elements**: Smooth animations and professional styling

### 📊 Data Capabilities
- **Multi-Parameter Analysis**: Temperature, salinity, pressure profiles
- **Geographic Coverage**: Global ocean coverage through ARGO network
- **Platform Tracking**: Individual float identification and tracking
- **Statistical Summaries**: Automatic data aggregation and analysis

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Internet connection for API access
- Modern web browser

### Installation

1. **Clone the Repository**
   ```bash
   git clone https://github.com/your-username/floatchat.git
   cd floatchat
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Application**
   ```bash
   streamlit run app_figma.py
   ```

5. **Access FloatChat**
   - Open your browser to `http://localhost:8501`
   - Start exploring ocean data with natural language queries!

### Alternative: Automated Setup
```bash
python setup.py  # Automated installation and setup
```

## 🔑 API Configuration

FloatChat uses two APIs that are pre-configured:

### Argovis API
- **Purpose**: Live ocean data access
- **Status**: ✅ Pre-configured with API key
- **Coverage**: Global ARGO float network

### Mistral AI
- **Purpose**: Intelligent response generation
- **Status**: ✅ Pre-configured via OpenRouter
- **Model**: Mistral-7B-Instruct

*No additional API key setup required - the application is ready to use!*

## 🏗️ Architecture

### System Design
```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Streamlit UI  │◄──►│  Final Chat      │◄──►│   Argovis API   │
│   (app_figma.py)│    │  Engine          │    │  (Ocean Data)   │
└─────────────────┘    │                  │    └─────────────────┘
                       │                  │    
                       │                  │    ┌─────────────────┐
                       │                  │◄──►│   Mistral AI    │
                       │                  │    │  (AI Responses) │
                       └──────────────────┘    └─────────────────┘
```

### Component Overview
- **Frontend**: Streamlit with professional UI design
- **Chat Engine**: Dual-API system for data + AI
- **Data Source**: Live Argovis API for ocean measurements
- **AI Backend**: Mistral AI for intelligent responses
- **State Management**: Session-based conversation memory

## 📊 Sample Queries

### Geographic Queries
```
"Show me recent temperature data from the Arabian Sea"
"What's the salinity near coordinates 15°N, 68°E?"
"Find ARGO floats in the Indian Ocean from last week"
```

### Temporal Analysis
```
"Compare ocean temperatures from the last 30 days"
"Show me the latest measurements from platform 2902746"
"What's changed in the Bay of Bengal recently?"
```

### Scientific Inquiries
```
"Explain the temperature-salinity relationship in this data"
"What do these pressure readings tell us about ocean depth?"
"How do these measurements compare to typical values?"
```

## 🛠️ Technology Stack

### Core Framework
- **Streamlit 1.28+**: Web application framework
- **Python 3.8+**: Primary programming language
- **Requests**: HTTP client for API communication

### AI & Data Processing
- **Mistral AI**: Large language model for responses
- **Argovis API**: Live ocean data source
- **Pandas/NumPy**: Data manipulation and analysis
- **JSON**: Data serialization and processing

### UI & Visualization
- **CSS3**: Advanced styling with glassmorphism effects
- **Font Awesome**: Professional icon library
- **Responsive Design**: Mobile-friendly interface
- **Gradient Animations**: Dynamic background effects

### Development Tools
- **Git**: Version control
- **Virtual Environment**: Dependency isolation
- **Logging**: Application monitoring and debugging

## 📁 Project Structure

```
floatchat/
├── 📄 app_figma.py              # Main Streamlit application
├── 📄 README.md                 # Project documentation
├── 📄 requirements.txt          # Python dependencies
├── 📄 setup.py                  # Automated setup script
├── 📁 models/                   # AI and data processing
│   ├── 📄 final_chat_engine.py  # Dual-API chat engine
│   ├── 📄 argovis_client.py     # Argovis API client
│   ├── 📄 argovis_chat_engine.py # Ocean data processor
│   └── 📄 chat_engine.py        # Base chat functionality
├── 📁 data/                     # Sample data files
├── 📁 utils/                    # Utility functions
├── 📁 scripts/                  # Setup and maintenance
└── 📁 visualizations/           # Plotting components
```

## 🌐 Data Sources & APIs

### Argovis API
- **URL**: https://argovis-api.colorado.edu
- **Purpose**: Real-time ARGO float data access
- **Coverage**: Global ocean measurements
- **Data Types**: Temperature, salinity, pressure, location
- **Update Frequency**: Near real-time

### ARGO Float Network
- **Global Coverage**: 4000+ active floats worldwide
- **Measurement Depth**: Surface to 2000m+ depth
- **Parameters**: Temperature, salinity, pressure, oxygen (BGC floats)
- **Data Quality**: Research-grade oceanographic measurements

### Mistral AI (via OpenRouter)
- **Model**: Mistral-7B-Instruct
- **Purpose**: Natural language understanding and response generation
- **Capabilities**: Oceanographic knowledge, data interpretation
- **Integration**: Seamless API communication

## 🎯 Use Cases

### Research & Education
- **Ocean Science Students**: Learn through interactive data exploration
- **Researchers**: Quick access to global ocean measurements
- **Educators**: Demonstrate oceanographic concepts with real data

### Operational Oceanography
- **Marine Operations**: Real-time ocean condition monitoring
- **Climate Studies**: Access to global temperature and salinity data
- **Environmental Monitoring**: Track ocean changes over time

### Public Engagement
- **Citizen Science**: Make ocean data accessible to the public
- **Science Communication**: Explain complex oceanographic concepts
- **Data Visualization**: Interactive exploration of ocean measurements

## 🔧 Development & Customization

### Adding New Features
1. **Extend Chat Engine**: Modify `models/final_chat_engine.py`
2. **UI Enhancements**: Update CSS in `app_figma.py`
3. **New Data Sources**: Add clients in `models/` directory
4. **Visualization**: Extend plotting capabilities

### Configuration Options
- **API Endpoints**: Modify base URLs in chat engine
- **Query Parameters**: Adjust data retrieval settings
- **UI Styling**: Customize CSS variables and themes
- **Response Formatting**: Modify AI prompt templates

### Testing & Debugging
```bash
# Run with debug logging
streamlit run app_figma.py --logger.level=debug

# Test API connections
python -c "from models.final_chat_engine import FinalChatEngine; engine = FinalChatEngine(); print(engine.process_query('test'))"
```

## 🤝 Contributing

We welcome contributions to FloatChat! Here's how you can help:

### Areas for Contribution
- **New Data Sources**: Integrate additional oceanographic APIs
- **Visualization Features**: Add new chart types and interactive elements
- **AI Capabilities**: Enhance natural language processing
- **UI/UX Improvements**: Refine the user interface and experience

### Development Process
1. Fork the repository
2. Create a feature branch
3. Make your changes with tests
4. Submit a pull request with detailed description

### Code Standards
- Follow PEP 8 Python style guidelines
- Add docstrings to all functions and classes
- Include error handling and logging
- Test new features thoroughly

## 📈 Performance & Scalability

### Current Capabilities
- **Concurrent Users**: Supports multiple simultaneous sessions
- **API Rate Limits**: Respects Argovis and Mistral AI limits
- **Response Time**: Typically 2-5 seconds for complex queries
- **Data Volume**: Handles thousands of ocean measurements

### Optimization Features
- **Caching**: Session-based state management
- **Error Handling**: Robust API failure recovery
- **Timeout Management**: Prevents hanging requests
- **Resource Efficiency**: Minimal memory footprint

## 🏆 Awards & Recognition

### Smart India Hackathon 2024
- **Challenge**: Ministry of Earth Sciences (MoES)
- **Problem Statement**: Ocean Data Accessibility
- **Innovation**: Real-time AI-powered ocean data exploration
- **Impact**: Democratizing access to oceanographic research

### Key Achievements
- ✅ **Real-time Integration**: Live ARGO data access
- ✅ **AI-Powered Insights**: Intelligent data interpretation
- ✅ **Professional Interface**: Production-ready UI/UX
- ✅ **Global Coverage**: Worldwide ocean data access

## 📞 Support & Contact

### Getting Help
- **Documentation**: Comprehensive README and code comments
- **Issues**: Report bugs via GitHub issues
- **Discussions**: Join community discussions
- **Email**: Contact the development team

### Community
- **GitHub**: Star and watch the repository
- **Contributions**: Submit pull requests and feature requests
- **Feedback**: Share your experience and suggestions

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **ARGO Program**: Global ocean observation network
- **Argovis Team**: API access and data infrastructure
- **Mistral AI**: Advanced language model capabilities
- **Streamlit Community**: Web application framework
- **INCOIS**: Indian National Centre for Ocean Information Services

---

**Built with ❤️ for ocean science and data accessibility**

*FloatChat - Making ocean data exploration as easy as having a conversation*