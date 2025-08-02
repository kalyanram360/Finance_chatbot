# 🏦 CognitieX - AI-Powered Financial Assistant

> An intelligent financial planning platform that gamifies learning through interactive experiences, powered by Google Gemini AI and IBM Watson NLU.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.68+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🌟 Overview

CognitieX is a revolutionary financial education platform that transforms complex financial concepts into engaging, interactive games. Using cutting-edge AI technology, it provides personalized financial advice and gamified learning experiences across three core areas: **Tax Planning**, **Investment Strategies**, and **Savings Goals**.

## ✨ Key Features

### 🎮 **Interactive Financial Games**
- **Tax Planning Game**: 10-month tax saving challenge with personalized strategies
- **Investment Game**: Risk-based portfolio management with real-world scenarios  
- **Savings Game**: Goal-oriented budgeting and emergency fund planning

### 🤖 **AI-Powered Intelligence**
- **Google Gemini AI**: Advanced natural language processing for personalized responses
- **IBM Watson NLU**: Intelligent text classification for accurate category detection
- **Smart Context Passing**: Seamless transition from chat to games with automatic prompt detection

### 💬 **Intelligent Chat Interface**
- Real-time financial advice and guidance
- Category-specific responses (Tax, Investment, Savings)
- Story Mode with gamified user progression
- Mobile-responsive design with modern UI

### 🎯 **Personalized Experience**
- Dynamic game generation based on user queries
- Context-aware responses using localStorage
- Progressive difficulty levels with achievement tracking
- Custom financial scenarios based on user profile

## 🏗️ Technology Stack

### **Backend**
- **Framework**: FastAPI (Python)
- **AI Services**: 
  - Google Gemini 2.5 Pro & 1.5 Flash
  - IBM Watson Natural Language Understanding
- **Environment Management**: python-dotenv
- **Templating**: Jinja2Templates

### **Frontend** 
- **Styling**: TailwindCSS 3.4.16
- **Icons**: RemixIcon 4.6.0
- **Fonts**: Google Fonts (Pacifico)
- **JavaScript**: Vanilla JS with modern ES6+ features

### **Infrastructure**
- **Web Server**: Uvicorn ASGI server
- **Static Files**: FastAPI StaticFiles
- **CORS**: FastAPI CORS middleware
- **Storage**: Browser localStorage for context management

## 📁 Project Structure

```
CognitieX/
├── backend_fastapi/
│   ├── main.py                 # FastAPI application entry point
│   ├── .env                    # Environment variables
│   ├── .gitignore             # Git ignore rules
│   ├── routes/
│   │   └── chat.py            # Chat and game route handlers
│   ├── core/
│   │   └── chat.py            # Core chat functionality
│   ├── models/
│   │   └── api_models.py      # Pydantic data models
│   ├── services/
│   │   └── ibm_classifier.py  # IBM Watson NLU service
│   ├── schemas/               # API schema definitions
│   └── templates/
│       ├── chat.html          # Main chat interface
│       ├── investment_game.html # Investment planning game
│       ├── savings_game_new.html # Savings planning game
│       └── taxte_game.html    # Tax planning game
└── test.py                    # Test scripts
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Google Gemini API key
- IBM Watson NLU credentials

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/kalyanram360/cognitivex_fastapi.git
   cd CognitieX
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install fastapi uvicorn python-dotenv google-generativeai ibm-watson jinja2
   ```

4. **Set up environment variables**
   ```bash
   cd backend_fastapi
   cp .env.example .env  # Create from template
   ```
   
   Edit `.env` file with your API credentials:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   IBM_WATSON_API_KEY=your_ibm_watson_api_key
   IBM_WATSON_URL=your_ibm_watson_service_url
   ```

5. **Run the application**
   ```bash
   cd backend_fastapi
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

6. **Access the application**
   - Open your browser and navigate to: `http://localhost:8000`
   - Chat interface: `http://localhost:8000/chat`

## 🎮 Game Modes

### 🎯 Tax Planning Game
- **Duration**: 10 months
- **Features**: Monthly income tracking, tax-saving options categorized by potential (High/Medium/Low)
- **Learning**: Section 80C, 80D, tax deductions, investment planning
- **Rewards**: Tax saving calculations, compliance tracking

### 📈 Investment Game  
- **Risk Levels**: Conservative, Moderate, Aggressive
- **Features**: Portfolio diversification, market scenarios, risk assessment
- **Learning**: Mutual funds, stocks, bonds, SIP planning
- **Rewards**: Return calculations, portfolio optimization

### 💰 Savings Game
- **Duration**: 10 months  
- **Features**: Budget tracking, emergency fund building, goal setting
- **Learning**: Financial discipline, expense management, saving strategies
- **Rewards**: Achievement tracking, milestone celebrations

## 🔧 API Endpoints

### Core Endpoints
```http
GET  /                    # Landing page
GET  /chat               # Main chat interface
POST /chat               # Chat message processing
```

### Game Endpoints
```http
GET  /tax-game           # Tax planning game interface
GET  /investment-game    # Investment planning game interface  
GET  /savings-game       # Savings planning game interface
POST /generate-tax-game  # Generate tax game data
POST /generate-investment-game # Generate investment game data
POST /generate-savings-game    # Generate savings game data
```

## 🤖 AI Integration

### Google Gemini AI
- **Models Used**: 
  - `gemini-2.5-pro` for complex game generation
  - `gemini-1.5-flash` for real-time chat responses
- **Capabilities**: Natural language understanding, personalized content generation, financial advice

### IBM Watson NLU
- **Features**: Text classification, keyword extraction, concept analysis
- **Use Cases**: Automatic categorization of user queries, sentiment analysis, topic detection
- **Integration**: Fallback classification with keyword matching

## 🎨 User Interface

### Design Features
- **Modern UI**: Clean, gradient-based design with TailwindCSS
- **Responsive**: Mobile-first approach with adaptive layouts
- **Interactive**: Real-time chat with typing indicators and smooth animations
- **Accessible**: ARIA compliance and keyboard navigation support

### Story Mode
- **Gamification**: XP system, achievement badges, progress tracking
- **Engagement**: Interactive quest system with financial challenges
- **Progression**: Level-based advancement with unlockable content

## 🔒 Security & Privacy

- **Environment Variables**: Secure API key management
- **No Data Storage**: Client-side context management only
- **CORS Protection**: Configured for secure cross-origin requests
- **Input Validation**: Pydantic models for API data validation

## 🚀 Deployment

### Local Development
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production Deployment
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Docker Deployment (Optional)
```dockerfile
FROM python:3.9-slim
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🧪 Testing

Run the test suite:
```bash
python test.py
```

Test individual components:
```bash
# Test IBM Watson integration
python -c "from services.ibm_classifier import ibm_classifier; print(ibm_classifier.classify_text('I want to save money for retirement'))"

# Test Gemini API connection
python -c "import google.generativeai as genai; genai.configure(api_key='your_key'); print('Connected!')"
```

## 📈 Performance Optimization

- **Async Processing**: FastAPI async/await for concurrent request handling
- **Caching**: Browser localStorage for context persistence
- **Lazy Loading**: On-demand game content generation
- **Error Handling**: Graceful fallback mechanisms for API failures

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Google Gemini AI** for powerful language processing capabilities
- **IBM Watson** for advanced natural language understanding
- **FastAPI** for the excellent web framework
- **TailwindCSS** for beautiful, responsive styling
- **RemixIcon** for the comprehensive icon library

## 📞 Support

For support, please open an issue on GitHub or contact the development team.

---

<div align="center">
  <p><strong>Made with ❤️ for Financial Education</strong></p>
  <p>Empowering users to make smarter financial decisions through AI-powered learning</p>
</div>
