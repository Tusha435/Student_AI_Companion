"""
Mood Analysis Models
Defines the structure for mood tracking and analysis
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from enum import Enum


class MoodCategory(str, Enum):
    """Mood categories for classification"""
    HAPPY = "happy"
    SAD = "sad"
    ANXIOUS = "anxious"
    STRESSED = "stressed"
    EXCITED = "excited"
    CONFUSED = "confused"
    ANGRY = "angry"
    CALM = "calm"
    MOTIVATED = "motivated"
    DEMOTIVATED = "demotivated"
    NEUTRAL = "neutral"


class MoodEntry(BaseModel):
    """Single mood data point"""
    student_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    mood: MoodCategory
    confidence: float = Field(..., ge=0, le=1, description="Prediction confidence")
    sentiment_score: float = Field(..., ge=-1, le=1)

    # Context
    message_id: Optional[str] = None
    triggers: List[str] = Field(default_factory=list, description="Detected mood triggers")


class MoodHistory(BaseModel):
    """Complete mood history for a student"""
    student_id: str
    entries: List[MoodEntry] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)
    last_updated: datetime = Field(default_factory=datetime.now)

    def add_entry(self, entry: MoodEntry):
        """Add a mood entry"""
        self.entries.append(entry)
        self.last_updated = datetime.now()

    def get_recent_moods(self, days: int = 7) -> List[MoodEntry]:
        """Get mood entries from the last N days"""
        cutoff = datetime.now() - timedelta(days=days)
        return [entry for entry in self.entries if entry.timestamp >= cutoff]

    def get_mood_distribution(self, days: int = 7) -> Dict[str, int]:
        """Get distribution of moods over last N days"""
        recent = self.get_recent_moods(days)
        distribution = {}
        for entry in recent:
            mood = entry.mood.value
            distribution[mood] = distribution.get(mood, 0) + 1
        return distribution

    def get_average_sentiment(self, days: int = 7) -> float:
        """Get average sentiment over last N days"""
        recent = self.get_recent_moods(days)
        if not recent:
            return 0.0
        return sum(entry.sentiment_score for entry in recent) / len(recent)

    def detect_concerning_patterns(self) -> List[str]:
        """Detect concerning mood patterns"""
        concerns = []
        recent_7_days = self.get_recent_moods(7)

        if not recent_7_days:
            return concerns

        # Check for consistently negative sentiment
        avg_sentiment = sum(e.sentiment_score for e in recent_7_days) / len(recent_7_days)
        if avg_sentiment < -0.5:
            concerns.append("consistently_negative_sentiment")

        # Check for high frequency of stress/anxiety
        mood_dist = self.get_mood_distribution(7)
        total = sum(mood_dist.values())
        if total > 0:
            stressed_ratio = (mood_dist.get("stressed", 0) + mood_dist.get("anxious", 0)) / total
            if stressed_ratio > 0.6:
                concerns.append("high_stress_anxiety")

        # Check for declining sentiment trend
        if len(recent_7_days) >= 5:
            first_half = recent_7_days[:len(recent_7_days)//2]
            second_half = recent_7_days[len(recent_7_days)//2:]

            avg_first = sum(e.sentiment_score for e in first_half) / len(first_half)
            avg_second = sum(e.sentiment_score for e in second_half) / len(second_half)

            if avg_second < avg_first - 0.3:
                concerns.append("declining_mood_trend")

        return concerns


class MoodReport(BaseModel):
    """Comprehensive mood analysis report"""
    student_id: str
    report_generated_at: datetime = Field(default_factory=datetime.now)
    period_days: int = Field(default=7)

    # Overall Statistics
    total_entries: int
    average_sentiment: float
    dominant_mood: str
    mood_distribution: Dict[str, int]

    # Trends
    sentiment_trend: str = Field(..., description="improving, stable, or declining")
    concerning_patterns: List[str] = Field(default_factory=list)

    # Recommendations
    recommendations: List[str] = Field(default_factory=list)
    requires_attention: bool = Field(default=False)
    parent_notification_recommended: bool = Field(default=False)

    # Detailed Insights
    insights: List[str] = Field(default_factory=list)

    class Config:
        json_schema_extra = {
            "example": {
                "student_id": "STU001",
                "period_days": 7,
                "total_entries": 15,
                "average_sentiment": -0.3,
                "dominant_mood": "stressed",
                "mood_distribution": {
                    "stressed": 6,
                    "anxious": 4,
                    "calm": 3,
                    "happy": 2
                },
                "sentiment_trend": "declining",
                "concerning_patterns": ["high_stress_anxiety", "declining_mood_trend"],
                "requires_attention": True,
                "parent_notification_recommended": True,
                "recommendations": [
                    "Increase engagement with stress-relief activities",
                    "Monitor for crisis indicators",
                    "Provide additional emotional support"
                ]
            }
        }


class SentimentAnalysisResult(BaseModel):
    """Result from sentiment analysis"""
    text: str
    sentiment_score: float = Field(..., ge=-1, le=1, description="Score from -1 (negative) to 1 (positive)")
    sentiment_label: str = Field(..., description="positive, negative, or neutral")
    confidence: float = Field(..., ge=0, le=1)


class MoodPredictionResult(BaseModel):
    """Result from mood prediction model"""
    text: str
    predicted_mood: MoodCategory
    confidence: float = Field(..., ge=0, le=1)
    mood_probabilities: Dict[str, float] = Field(
        default_factory=dict,
        description="Probability distribution over all mood categories"
    )
