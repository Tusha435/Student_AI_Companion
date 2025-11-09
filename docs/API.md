# API Documentation

Complete API reference for Student AI Companion backend.

## Base URL

Development: `http://localhost:8000`
Production: `https://your-domain.com`

## Authentication

Currently, the API uses student_id for identification. In production, implement proper authentication.

---

## Chat Endpoints

### Send Message

Send a message and receive AI response.

**Endpoint:** `POST /api/chat/message`

**Request Body:**
```json
{
  "student_id": "STU_12345678",
  "message": "I'm feeling stressed about my exams"
}
```

**Response:**
```json
{
  "message_id": "MSG_abc123def456",
  "response": "I understand exam stress can be overwhelming...",
  "sentiment_score": -0.4,
  "mood_detected": "stressed",
  "crisis_detected": false,
  "helplines": null,
  "thought_of_day": "Success is not final, failure is not fatal...",
  "reward": {
    "type": "friendship_advice",
    "title": "Be a Good Listener",
    "content": "...",
    "badge": "🤝 Friendship Builder"
  },
  "timestamp": "2025-01-15T10:30:00Z"
}
```

### Get Chat History

Retrieve conversation history for a student.

**Endpoint:** `GET /api/chat/history/{student_id}`

**Query Parameters:**
- `limit` (optional): Number of messages to retrieve (default: 20)

**Response:**
```json
{
  "student_id": "STU_12345678",
  "messages": [
    {
      "message_id": "MSG_001",
      "role": "user",
      "content": "Hello!",
      "timestamp": "2025-01-15T10:00:00Z",
      "sentiment_score": 0.8,
      "mood_detected": "happy"
    }
  ],
  "total_messages": 50,
  "average_sentiment": 0.3
}
```

---

## Student Management

### Register Student

Create a new student profile.

**Endpoint:** `POST /api/student/register`

**Request Body:**
```json
{
  "name": "Priya Sharma",
  "age": 14,
  "grade": 9,
  "gender": "female",
  "country": "India",
  "state": "Maharashtra",
  "city": "Mumbai",
  "parent_name": "Rajesh Sharma",
  "parent_email": "rajesh@example.com",
  "parent_phone": "+919876543210"
}
```

**Response:**
```json
{
  "student_id": "STU_A1B2C3D4",
  "name": "Priya Sharma",
  "age": 14,
  "grade": 9,
  "gender": "female",
  "country": "India",
  "created_at": "2025-01-15T10:00:00Z",
  "last_active": "2025-01-15T10:00:00Z"
}
```

### Get Student Profile

**Endpoint:** `GET /api/student/{student_id}`

**Response:**
```json
{
  "student_id": "STU_A1B2C3D4",
  "name": "Priya Sharma",
  "age": 14,
  "grade": 9,
  "interests": ["science", "reading"],
  "parent_email": "rajesh@example.com"
}
```

### Update Student Profile

**Endpoint:** `PUT /api/student/{student_id}`

**Request Body:**
```json
{
  "interests": ["science", "art", "music"],
  "learning_style": "visual"
}
```

### Get Student Memory

Retrieve what the system remembers about the student.

**Endpoint:** `GET /api/student/{student_id}/memory`

**Response:**
```json
{
  "student_id": "STU_A1B2C3D4",
  "favorite_subjects": ["science", "math"],
  "hobbies": ["reading", "drawing"],
  "goals": ["get better grades", "make new friends"],
  "creative_ideas": [
    {
      "idea": "Create a study app with gamification",
      "category": "innovation",
      "timestamp": "2025-01-15T10:00:00Z"
    }
  ],
  "last_updated": "2025-01-15T12:00:00Z"
}
```

### Save Student Idea

**Endpoint:** `POST /api/student/{student_id}/idea`

**Query Parameters:**
- `idea`: The creative idea (required)
- `category`: Category (default: "general")

**Response:**
```json
{
  "message": "Idea saved successfully",
  "idea": "Build a robot that helps with homework",
  "category": "innovation"
}
```

---

## Analytics Endpoints

### Get Mood History

**Endpoint:** `GET /api/analytics/mood/{student_id}`

**Query Parameters:**
- `days` (optional): Number of days to retrieve (default: 7)

**Response:**
```json
{
  "student_id": "STU_A1B2C3D4",
  "period_days": 7,
  "moods": [
    {
      "timestamp": "2025-01-15T10:00:00Z",
      "mood": "happy",
      "confidence": 0.85,
      "sentiment_score": 0.6
    }
  ],
  "mood_distribution": {
    "happy": 5,
    "stressed": 3,
    "calm": 2
  },
  "average_sentiment": 0.3
}
```

### Generate Mood Report

**Endpoint:** `GET /api/analytics/report/{student_id}`

**Query Parameters:**
- `period_days` (optional): Report period (default: 7)

**Response:**
```json
{
  "student_id": "STU_A1B2C3D4",
  "period_days": 7,
  "total_entries": 15,
  "average_sentiment": -0.3,
  "dominant_mood": "stressed",
  "mood_distribution": {
    "stressed": 6,
    "anxious": 4,
    "calm": 5
  },
  "sentiment_trend": "declining",
  "concerning_patterns": ["high_stress_anxiety", "declining_mood_trend"],
  "requires_attention": true,
  "parent_notification_recommended": false,
  "recommendations": [
    "Increase engagement with stress-relief activities",
    "Practice deep breathing exercises"
  ],
  "insights": [
    "Common mood triggers: exams, homework, peer pressure"
  ]
}
```

### Get Sentiment Trends

**Endpoint:** `GET /api/analytics/sentiment/{student_id}`

**Query Parameters:**
- `days` (optional): Number of days (default: 7)

**Response:**
```json
{
  "student_id": "STU_A1B2C3D4",
  "period_days": 7,
  "sentiment_timeline": [
    {
      "timestamp": "2025-01-15T10:00:00Z",
      "sentiment_score": 0.5,
      "mood": "happy"
    }
  ],
  "average_sentiment": 0.3,
  "concerning_patterns": [],
  "total_data_points": 15
}
```

---

## Engagement Endpoints

### Get Thought of the Day

**Endpoint:** `GET /api/engagement/thought-of-day`

**Response:**
```json
{
  "thought": "Believe you can and you're halfway there.",
  "author": "Theodore Roosevelt",
  "category": "motivation"
}
```

### Get Fun Fact

**Endpoint:** `GET /api/engagement/fun-fact`

**Response:**
```json
{
  "fun_fact": "The human brain can generate enough electricity to power a light bulb!"
}
```

### Get Brain Teaser

**Endpoint:** `GET /api/engagement/brain-teaser`

**Response:**
```json
{
  "question": "I speak without a mouth and hear without ears. What am I?",
  "answer": "An echo"
}
```

### Get Reward

**Endpoint:** `GET /api/engagement/reward/{reward_type}`

**Path Parameters:**
- `reward_type`: One of: `friendship`, `innovation`, `general`

**Query Parameters:**
- `context` (optional): Context for personalization

**Response:**
```json
{
  "type": "friendship_advice",
  "title": "Start Small Conversations",
  "content": "Begin with simple questions...",
  "action_item": "Try starting a conversation with someone new this week!",
  "badge": "🤝 Friendship Builder"
}
```

### Get Motivational Content

**Endpoint:** `GET /api/engagement/motivation`

**Query Parameters:**
- `context` (optional): Context (e.g., "exam", "competition")

**Response:**
```json
{
  "message": "Exams are not about being perfect...",
  "tip": "Break your study into focused 25-minute sessions!"
}
```

---

## Status Endpoints

### Health Check

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy",
  "vector_store_documents": 150,
  "api_configured": true
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid request parameters"
}
```

### 404 Not Found
```json
{
  "detail": "Student not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "An internal server error occurred",
  "type": "ValueError"
}
```

---

## Rate Limiting

In production, implement rate limiting:
- Chat: 60 requests/minute per student
- Analytics: 30 requests/minute per student
- Registration: 10 requests/hour per IP

---

## Webhooks (Future)

For parent notifications and real-time updates.

**POST** `/api/webhooks/crisis`

Triggered when crisis is detected.

---

## Best Practices

1. **Always validate student_id** before making requests
2. **Handle errors gracefully** - display user-friendly messages
3. **Implement retries** for transient failures
4. **Cache static data** (thought of day, fun facts)
5. **Use pagination** for large datasets
6. **Respect rate limits** in production

---

## Code Examples

### JavaScript/React

```javascript
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000'
});

// Send message
const sendMessage = async (studentId, message) => {
  const response = await api.post('/api/chat/message', {
    student_id: studentId,
    message: message
  });
  return response.data;
};

// Get mood report
const getMoodReport = async (studentId) => {
  const response = await api.get(`/api/analytics/report/${studentId}`);
  return response.data;
};
```

### Python

```python
import requests

API_BASE = "http://localhost:8000"

def send_message(student_id: str, message: str):
    response = requests.post(
        f"{API_BASE}/api/chat/message",
        json={"student_id": student_id, "message": message}
    )
    return response.json()

def get_mood_report(student_id: str, days: int = 7):
    response = requests.get(
        f"{API_BASE}/api/analytics/report/{student_id}",
        params={"period_days": days}
    )
    return response.json()
```

---

For more details, visit the interactive API docs at `/docs` (Swagger UI) or `/redoc` when running the server.
