# Student AI Companion - System Architecture

## Overview
A comprehensive AI-powered psychology companion for students (grades 6-12) with Cache Augmented Generation (CAG), sentiment analysis, crisis detection, and personalized support.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (React)                         │
│  - Professional UI/UX                                        │
│  - Chat Interface                                            │
│  - Mood Visualization Dashboard                             │
│  - Daily Thought Display                                     │
│  - Rewards & Achievement System                              │
└──────────────────┬──────────────────────────────────────────┘
                   │ REST API
┌──────────────────▼──────────────────────────────────────────┐
│                Backend (FastAPI - Python)                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           CAG Chatbot Engine                          │  │
│  │  - Context retrieval from ChromaDB                    │  │
│  │  - OpenAI GPT-4 integration                          │  │
│  │  - Complex prompt engineering                         │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │     Crisis Detection & Safety Module                  │  │
│  │  - Self-harm keyword detection                       │  │
│  │  - Red flag conversation marking                     │  │
│  │  - Parent notification system                        │  │
│  │  - Indian helpline number provision                  │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │        Sentiment & Mood Analysis Module               │  │
│  │  - Transformer-based sentiment analysis              │  │
│  │  - Deep learning mood prediction                     │  │
│  │  - Early warning report generation                   │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │            Memory & Context Module                    │  │
│  │  - Student profile storage (JSON)                    │  │
│  │  - Important chat message recording                  │  │
│  │  - Conversation history tracking                     │  │
│  │  - Ideas & creativity capture                        │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │          Engagement & Reward Module                   │  │
│  │  - Daily thought-of-the-day                          │  │
│  │  - Advice & innovative ideas generation              │  │
│  │  - Friendship-building suggestions                   │  │
│  │  - Competitive ideology content                      │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────────┬──────────────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────────────┐
│                  Data Layer                                  │
│  ┌────────────┐  ┌────────────┐  ┌─────────────────────┐  │
│  │ ChromaDB   │  │   JSON     │  │   PDF Resources     │  │
│  │  Vector    │  │  Student   │  │  Child Psychology   │  │
│  │  Store     │  │  Profiles  │  │   Documents         │  │
│  └────────────┘  └────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Technology Stack

### Backend
- **Framework**: FastAPI (Python 3.10+)
- **AI/ML**: OpenAI GPT-4, Transformers (Hugging Face)
- **Vector Store**: ChromaDB with OpenAI embeddings
- **Sentiment Analysis**: transformers (distilbert-base-uncased-finetuned-sst-2-english)
- **Mood Prediction**: Custom deep learning model (LSTM/Transformer)
- **PDF Processing**: PyPDF2, pdfplumber
- **Environment**: python-dotenv

### Frontend
- **Framework**: React 18
- **UI Library**: Material-UI (MUI)
- **State Management**: React Context API / Redux
- **HTTP Client**: Axios
- **Routing**: React Router
- **Styling**: CSS Modules + Emotion

### Database & Storage
- **Vector Database**: ChromaDB (for embeddings)
- **Student Data**: JSON files (structured storage)
- **Chat History**: JSON with timestamped records
- **PDF Storage**: Local file system

## Core Features

### 1. Cache Augmented Generation (CAG) Chatbot
- Retrieves relevant psychology context from ChromaDB
- Uses OpenAI embeddings for semantic search
- GPT-4 for response generation
- Grade-specific content (6-12)

### 2. Crisis Detection System
- Real-time monitoring for self-harm keywords
- Multi-language support (English, Hindi)
- Automatic helpline number provision
- Red flag conversation marking
- Silent parent notification (child unaware)
- Crisis intervention protocols

### 3. Sentiment & Mood Analysis
- Transformer-based sentiment scoring
- Deep learning mood classification
- Historical mood tracking
- Early warning reports for parents/guardians

### 4. Memory System
- JSON-based student profiles
- Stores: name, age, grade, address, country
- Important conversation highlights
- Student ideas & creativity capture
- Context-aware responses

### 5. Engagement Features
- Daily thought-of-the-day
- Friendship-building advice
- Innovative idea suggestions
- Competitive motivation content
- Gamification elements

### 6. PDF Psychology Resources
- Curated child psychology documents
- Age-appropriate content retrieval
- Embedded in vector store for context

## Data Flow

### Chat Message Flow
```
User Message → Frontend
    ↓
Backend API Endpoint
    ↓
┌─────────────────────────────┐
│ 1. Memory Module            │ → Retrieve student context
│ 2. Crisis Detection         │ → Check for red flags
│ 3. Sentiment Analysis       │ → Analyze mood
│ 4. Vector Store Query       │ → Get relevant psychology context
│ 5. Prompt Engineering       │ → Build complex prompt
│ 6. OpenAI API Call          │ → Generate response
│ 7. Response Post-Processing │ → Add rewards/thoughts
│ 8. Store Important Messages │ → Update memory
└─────────────────────────────┘
    ↓
Response → Frontend → Display
```

## Security & Privacy

1. **Data Protection**
   - Local JSON storage (no cloud exposure)
   - Encrypted sensitive data
   - Minimal data collection

2. **Crisis Handling**
   - Immediate helpline provision
   - Parent notification via email/SMS
   - Conversation flagging without child awareness

3. **Age-Appropriate Content**
   - Grade-level filtering
   - Content moderation
   - Safe conversation boundaries

## Modular Code Structure

```
Student_AI_Companion/
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI app entry
│   │   ├── config.py                  # Configuration
│   │   ├── models/
│   │   │   ├── student.py             # Student data models
│   │   │   ├── chat.py                # Chat message models
│   │   │   └── mood.py                # Mood analysis models
│   │   ├── services/
│   │   │   ├── cag_chatbot.py         # CAG chatbot core
│   │   │   ├── crisis_detection.py    # Crisis detection
│   │   │   ├── sentiment_analysis.py  # Sentiment scoring
│   │   │   ├── mood_prediction.py     # ML mood prediction
│   │   │   ├── memory_manager.py      # Memory & context
│   │   │   ├── vector_store.py        # ChromaDB operations
│   │   │   ├── engagement.py          # Rewards & thoughts
│   │   │   └── parent_notification.py # Parent alerts
│   │   ├── routes/
│   │   │   ├── chat.py                # Chat endpoints
│   │   │   ├── student.py             # Student management
│   │   │   ├── analytics.py           # Mood reports
│   │   │   └── resources.py           # PDF resources
│   │   └── utils/
│   │       ├── prompts.py             # Prompt templates
│   │       ├── pdf_processor.py       # PDF handling
│   │       └── helplines.py           # Crisis helpline data
│   ├── data/
│   │   ├── students/                  # Student JSON profiles
│   │   ├── chats/                     # Chat history
│   │   ├── pdfs/                      # Psychology PDFs
│   │   └── chroma_db/                 # Vector store
│   ├── ml_models/
│   │   ├── mood_classifier/           # Trained mood model
│   │   └── train_mood_model.py        # Training script
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatInterface.jsx      # Main chat UI
│   │   │   ├── MoodDashboard.jsx      # Mood visualization
│   │   │   ├── DailyThought.jsx       # Thought display
│   │   │   ├── RewardSystem.jsx       # Achievements
│   │   │   └── StudentProfile.jsx     # Profile management
│   │   ├── services/
│   │   │   └── api.js                 # API client
│   │   ├── context/
│   │   │   └── StudentContext.js      # Global state
│   │   ├── App.jsx
│   │   └── index.jsx
│   ├── package.json
│   └── public/
├── docs/
│   ├── API.md                         # API documentation
│   ├── DEPLOYMENT.md                  # Deployment guide
│   └── USER_GUIDE.md                  # User manual
├── ARCHITECTURE.md                    # This file
├── README.md
└── .gitignore
```

## API Endpoints

### Chat
- `POST /api/chat/message` - Send message, get AI response
- `GET /api/chat/history/{student_id}` - Get chat history
- `POST /api/chat/flag/{chat_id}` - Manual flag conversation

### Student Management
- `POST /api/student/register` - Create student profile
- `GET /api/student/{student_id}` - Get student details
- `PUT /api/student/{student_id}` - Update student info

### Analytics
- `GET /api/analytics/mood/{student_id}` - Mood history
- `GET /api/analytics/report/{student_id}` - Generate report
- `GET /api/analytics/sentiment/{student_id}` - Sentiment trends

### Engagement
- `GET /api/engagement/thought-of-day` - Daily thought
- `GET /api/engagement/rewards/{student_id}` - Student rewards
- `POST /api/engagement/idea` - Save student idea

## Deployment Considerations

1. **Environment Variables**
   - OpenAI API key
   - Email/SMS credentials for parent notifications
   - ChromaDB path
   - Secret keys

2. **Scaling**
   - Containerization (Docker)
   - Load balancing for multiple students
   - Database migration to PostgreSQL if needed

3. **Monitoring**
   - Crisis event logging
   - API usage tracking
   - Error monitoring (Sentry)

## Ethical Considerations

1. **Child Safety First**
   - Immediate crisis intervention
   - Professional help recommendations
   - Never replace professional therapy

2. **Transparency**
   - Clear AI disclosure
   - Privacy policy for parents
   - Data usage transparency

3. **Age-Appropriate**
   - Content filtering by grade
   - Positive reinforcement
   - Educational value

## Future Enhancements

1. Multi-language support (Hindi, regional languages)
2. Voice interface integration
3. Mobile app (React Native)
4. Group therapy sessions
5. Professional psychologist integration
6. Advanced analytics dashboard for schools
7. Personalized learning path recommendations
