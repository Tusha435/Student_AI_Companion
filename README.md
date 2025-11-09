# Student AI Companion 🎓💭

A comprehensive AI-powered psychology companion for students (Grades 6-12) with **Cache Augmented Generation (CAG)**, crisis detection, sentiment analysis, and personalized mental health support.

## 🌟 Features

### Core Features
- ✅ **CAG Chatbot** - Cache Augmented Generation using OpenAI GPT-4 and ChromaDB
- ✅ **Crisis Detection** - Real-time self-harm and suicide ideation detection with immediate intervention
- ✅ **Sentiment Analysis** - Transformer-based sentiment scoring
- ✅ **Mood Prediction** - Deep learning-based mood classification and tracking
- ✅ **Memory System** - JSON-based student profile and conversation memory
- ✅ **Parent Notification** - Silent crisis alerts via email/SMS (child unaware)
- ✅ **Daily Engagement** - Thought of the day, rewards, motivational content
- ✅ **PDF Integration** - Child psychology resources embedded in vector store
- ✅ **Analytics Dashboard** - Mood trends, reports, and early warning system

### Safety Features
- 🚨 Multi-language crisis keyword detection (English, Hindi)
- 📞 Indian helpline provision (Childline, Vandrevala Foundation, AASRA)
- 📧 Automatic parent notification for severe crises
- 🔴 Red flag conversation marking
- 📊 Early warning reports based on mood patterns

### Engagement Features
- 💭 Daily thought-of-the-day quotes
- 🎁 Reward system with friendship advice
- 💡 Innovation prompts to spark creativity
- 🧠 Fun facts and brain teasers
- 🏆 Motivational content to maintain competitiveness

## 🏗️ Architecture

```
Student_AI_Companion/
├── backend/              # FastAPI Python backend
│   ├── app/
│   │   ├── models/       # Data models
│   │   ├── services/     # Core services (CAG, crisis, sentiment, etc.)
│   │   ├── routes/       # API endpoints
│   │   └── utils/        # Utilities (PDF processor, etc.)
│   ├── data/             # Data storage (JSON, ChromaDB, PDFs)
│   └── ml_models/        # Machine learning models
├── frontend/             # React frontend with Material-UI
│   └── src/
│       ├── components/   # UI components
│       └── services/     # API client
└── docs/                 # Documentation
```

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- OpenAI API key

### Backend Setup

1. **Navigate to backend directory:**
```bash
cd backend
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure environment:**
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key and other configurations
```

5. **Run the server:**
```bash
python -m app.main
# Or use uvicorn directly:
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory:**
```bash
cd frontend
```

2. **Install dependencies:**
```bash
npm install
```

3. **Run development server:**
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## 📚 API Documentation

Once the backend is running, visit:
- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

### Key Endpoints

#### Chat
- `POST /api/chat/message` - Send message and get AI response
- `GET /api/chat/history/{student_id}` - Get conversation history

#### Student Management
- `POST /api/student/register` - Register new student
- `GET /api/student/{student_id}` - Get student profile
- `POST /api/student/{student_id}/idea` - Save creative idea

#### Analytics
- `GET /api/analytics/mood/{student_id}` - Get mood history
- `GET /api/analytics/report/{student_id}` - Generate mood report
- `GET /api/analytics/sentiment/{student_id}` - Get sentiment trends

#### Engagement
- `GET /api/engagement/thought-of-day` - Get daily thought
- `GET /api/engagement/reward/{type}` - Get reward (friendship/innovation/general)
- `GET /api/engagement/motivation` - Get motivational content

## 🔧 Configuration

### Environment Variables

#### Required
- `OPENAI_API_KEY` - Your OpenAI API key

#### Optional (for full functionality)
- `SMTP_USERNAME` - Email for parent notifications
- `SMTP_PASSWORD` - Email password (app password recommended)
- `TWILIO_ACCOUNT_SID` - Twilio SID for SMS notifications
- `TWILIO_AUTH_TOKEN` - Twilio auth token
- `TWILIO_PHONE_NUMBER` - Twilio phone number

See `.env.example` for all available configurations.

## 🧠 How It Works

### Cache Augmented Generation (CAG) Pipeline

1. **Student Message** → Received by chat endpoint
2. **Crisis Detection** → Analyze for self-harm/suicide keywords
3. **Sentiment Analysis** → Score emotional tone (-1 to 1)
4. **Mood Prediction** → Classify mood category
5. **Memory Retrieval** → Load student context and history
6. **Vector Search** → Query ChromaDB for relevant psychology knowledge
7. **Prompt Engineering** → Build complex context-aware prompt
8. **OpenAI Generation** → Generate empathetic response
9. **Post-Processing** → Add engagement features (rewards, thoughts)
10. **Memory Update** → Save important conversation details
11. **Parent Notification** → Alert if crisis detected (severe cases)

### Crisis Detection System

- **Keyword Matching:** Multi-language detection (English, Hindi)
- **Severity Scoring:** 0.0 to 1.0 based on keywords and context
- **Threshold:** Configurable (default: 0.7)
- **Response:** Immediate helpline provision + empathetic support
- **Parent Alert:** Automatic for severity ≥ 0.75 (configurable)
- **Logging:** All crisis events logged for safety

## 📊 Data Storage

### JSON Files (Local Storage)
- **Student Profiles:** `data/students/{student_id}_profile.json`
- **Student Memory:** `data/students/{student_id}_memory.json`
- **Chat History:** `data/chats/{student_id}_conversations.json`
- **Mood History:** `data/chats/{student_id}_mood.json`

### Vector Database
- **ChromaDB:** `data/chroma_db/`
- Stores psychology knowledge with OpenAI embeddings
- Enables semantic search for relevant context

## 🛡️ Safety & Ethics

### Child Safety First
- ✅ Immediate crisis intervention with helpline numbers
- ✅ Professional help recommendations
- ✅ Parent notification for severe cases
- ✅ Clear disclosure that AI is not a replacement for therapy

### Privacy
- ✅ Local data storage (no cloud exposure)
- ✅ Minimal data collection
- ✅ Parent notification only in crisis situations
- ✅ Transparent data usage

### Age-Appropriate Content
- ✅ Grade-level filtering (6-12)
- ✅ Content moderation
- ✅ Positive reinforcement approach
- ✅ Educational value focus

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest tests/
```

### Frontend Tests
```bash
cd frontend
npm test
```

## 📦 Deployment

See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for production deployment instructions.

## 🤝 Contributing

This project is designed for educational and mental health support purposes. Contributions are welcome!

## 📝 License

This project is provided as-is for educational purposes.

## 🆘 Crisis Resources

### Indian Helplines (24/7)
- **Childline India:** 1098
- **Vandrevala Foundation:** 1860-2662-345
- **AASRA:** 9820466726
- **Sneha India:** 044-24640050
- **iCall (TISS):** 9152987821
- **Fortis Stress Helpline:** 8376804102

## 📞 Support

For technical support or questions, please open an issue on GitHub.

---

**Disclaimer:** This AI companion is designed to provide support and guidance but is NOT a replacement for professional mental health services. If you or someone you know is in crisis, please contact professional help immediately.

**Built with ❤️ for student mental health and well-being**
