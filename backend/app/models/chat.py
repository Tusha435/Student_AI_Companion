"""
Chat Message Models
Defines the structure for chat messages and conversation history
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class MessageRole(str, Enum):
    """Message sender role"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ChatMessage(BaseModel):
    """Individual chat message"""
    message_id: str = Field(..., description="Unique message identifier")
    student_id: str = Field(..., description="Student who sent/received message")
    role: MessageRole
    content: str = Field(..., min_length=1)
    timestamp: datetime = Field(default_factory=datetime.now)

    # Metadata
    sentiment_score: Optional[float] = Field(None, ge=-1, le=1, description="Sentiment score (-1 to 1)")
    mood_detected: Optional[str] = Field(None, description="Detected mood category")
    crisis_flag: bool = Field(default=False, description="Crisis detected in message")
    important: bool = Field(default=False, description="Mark as important for memory")

    # Context
    context_used: Optional[List[str]] = Field(None, description="Context chunks used for response")

    class Config:
        json_schema_extra = {
            "example": {
                "message_id": "MSG001",
                "student_id": "STU001",
                "role": "user",
                "content": "I feel really stressed about my exams",
                "sentiment_score": -0.6,
                "mood_detected": "stressed",
                "crisis_flag": False,
                "important": True
            }
        }


class ConversationHistory(BaseModel):
    """Complete conversation history for a student"""
    student_id: str
    messages: List[ChatMessage] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)
    last_updated: datetime = Field(default_factory=datetime.now)

    # Conversation Statistics
    total_messages: int = Field(default=0)
    crisis_events: int = Field(default=0)
    average_sentiment: float = Field(default=0.0)

    def add_message(self, message: ChatMessage):
        """Add a message to conversation history"""
        self.messages.append(message)
        self.total_messages += 1
        self.last_updated = datetime.now()

        if message.crisis_flag:
            self.crisis_events += 1

        # Update average sentiment
        sentiments = [m.sentiment_score for m in self.messages if m.sentiment_score is not None]
        if sentiments:
            self.average_sentiment = sum(sentiments) / len(sentiments)

    def get_recent_messages(self, limit: int = 10) -> List[ChatMessage]:
        """Get recent messages"""
        return self.messages[-limit:]

    def get_context_window(self, window_size: int = 5) -> List[Dict[str, str]]:
        """Get recent messages formatted for OpenAI API"""
        recent = self.get_recent_messages(window_size)
        return [
            {"role": msg.role.value, "content": msg.content}
            for msg in recent
        ]


class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    student_id: str
    message: str = Field(..., min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    message_id: str
    response: str
    sentiment_score: float
    mood_detected: str
    crisis_detected: bool
    helplines: Optional[List[Dict[str, str]]] = None
    thought_of_day: Optional[str] = None
    reward: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.now)


class CrisisEvent(BaseModel):
    """Crisis event record"""
    event_id: str
    student_id: str
    message_id: str
    detected_at: datetime = Field(default_factory=datetime.now)
    message_content: str
    crisis_keywords: List[str]
    severity_score: float = Field(..., ge=0, le=1)
    parent_notified: bool = Field(default=False)
    notification_sent_at: Optional[datetime] = None
    intervention_provided: bool = Field(default=True)
    helplines_provided: List[str] = Field(default_factory=list)

    # Follow-up
    resolved: bool = Field(default=False)
    resolved_at: Optional[datetime] = None
    notes: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "event_id": "CRISIS001",
                "student_id": "STU001",
                "message_id": "MSG123",
                "message_content": "I don't want to live anymore",
                "crisis_keywords": ["self-harm", "suicide"],
                "severity_score": 0.95,
                "parent_notified": True,
                "helplines_provided": ["1860-2662-345", "1098"]
            }
        }
