"""
Mood Prediction Service
Uses deep learning to predict student mood from text
Provides early warning reports based on mood patterns
"""

from typing import Dict, List, Optional
import numpy as np
from datetime import datetime, timedelta
from app.config import get_settings, MOOD_CATEGORIES
from app.models.mood import (
    MoodCategory, MoodEntry, MoodHistory, MoodReport,
    MoodPredictionResult
)
from app.services.sentiment_analysis import sentiment_analyzer
from loguru import logger
import json
import os


class MoodPredictionService:
    """Service for predicting mood and generating reports"""

    def __init__(self):
        self.settings = get_settings()
        self.model = None
        self._mood_keyword_mapping = self._build_mood_keywords()
        self._initialize_model()

    def _initialize_model(self):
        """Initialize the mood prediction model"""
        try:
            # In production, load a trained LSTM/Transformer model
            # For now, we'll use a rule-based approach with keyword matching
            logger.info("Mood prediction service initialized with keyword-based approach")
            # TODO: Implement actual deep learning model
            # self.model = load_model(self.settings.mood_model_path)

        except Exception as e:
            logger.error(f"Failed to load mood model: {e}")
            logger.warning("Using keyword-based mood prediction")

    def _build_mood_keywords(self) -> Dict[str, List[str]]:
        """Build keyword mapping for each mood category"""
        return {
            "happy": [
                "happy", "joy", "joyful", "excited", "great", "awesome",
                "wonderful", "love", "fantastic", "amazing", "cheerful",
                "delighted", "pleased", "content", "glad"
            ],
            "sad": [
                "sad", "unhappy", "down", "blue", "disappointed",
                "heartbroken", "sorrowful", "upset", "miserable", "gloomy"
            ],
            "anxious": [
                "anxious", "anxiety", "worried", "nervous", "uneasy",
                "apprehensive", "tense", "restless", "fearful", "concerned",
                "panic", "panicking", "overthinking"
            ],
            "stressed": [
                "stressed", "stress", "overwhelmed", "pressure", "burden",
                "exhausted", "tired", "overworked", "swamped", "stretched",
                "deadline", "exam stress", "too much"
            ],
            "excited": [
                "excited", "thrilled", "eager", "enthusiastic", "pumped",
                "looking forward", "can't wait", "anticipating", "energized"
            ],
            "confused": [
                "confused", "puzzled", "uncertain", "unsure", "lost",
                "don't understand", "complicated", "perplexed", "baffled",
                "unclear", "mixed up"
            ],
            "angry": [
                "angry", "mad", "furious", "irritated", "annoyed",
                "frustrated", "rage", "pissed", "upset", "bothered",
                "infuriated", "aggravated"
            ],
            "calm": [
                "calm", "peaceful", "relaxed", "serene", "tranquil",
                "composed", "at ease", "cool", "collected", "chilled"
            ],
            "motivated": [
                "motivated", "determined", "driven", "focused", "inspired",
                "ambitious", "goal-oriented", "ready", "committed", "dedicated"
            ],
            "demotivated": [
                "demotivated", "unmotivated", "lazy", "uninterested",
                "bored", "apathetic", "indifferent", "listless", "lethargic",
                "don't care", "gave up", "pointless"
            ]
        }

    def predict_mood(self, text: str, sentiment_score: Optional[float] = None) -> MoodPredictionResult:
        """
        Predict mood from text

        Args:
            text: Input text to analyze
            sentiment_score: Pre-calculated sentiment score (optional)

        Returns:
            MoodPredictionResult with predicted mood and probabilities
        """
        if not text or not text.strip():
            return MoodPredictionResult(
                text=text,
                predicted_mood=MoodCategory.NEUTRAL,
                confidence=0.0,
                mood_probabilities={}
            )

        # Get sentiment if not provided
        if sentiment_score is None:
            sentiment_result = sentiment_analyzer.analyze(text)
            sentiment_score = sentiment_result.sentiment_score

        # Calculate mood probabilities based on keywords
        text_lower = text.lower()
        mood_scores = {}

        for mood, keywords in self._mood_keyword_mapping.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            mood_scores[mood] = score

        # Apply sentiment-based adjustments
        if sentiment_score > 0.5:
            mood_scores["happy"] = mood_scores.get("happy", 0) + 2
            mood_scores["excited"] = mood_scores.get("excited", 0) + 1
        elif sentiment_score < -0.5:
            mood_scores["sad"] = mood_scores.get("sad", 0) + 2
            mood_scores["stressed"] = mood_scores.get("stressed", 0) + 1

        # Normalize to probabilities
        total_score = sum(mood_scores.values())

        if total_score == 0:
            # No keywords matched, use sentiment to determine mood
            if sentiment_score > 0.3:
                predicted_mood = MoodCategory.HAPPY
                confidence = abs(sentiment_score)
            elif sentiment_score < -0.3:
                predicted_mood = MoodCategory.SAD
                confidence = abs(sentiment_score)
            else:
                predicted_mood = MoodCategory.NEUTRAL
                confidence = 0.5

            mood_probabilities = {predicted_mood.value: confidence}

        else:
            mood_probabilities = {
                mood: round(score / total_score, 3)
                for mood, score in mood_scores.items()
                if score > 0
            }

            # Get mood with highest probability
            predicted_mood_str = max(mood_probabilities, key=mood_probabilities.get)
            predicted_mood = MoodCategory(predicted_mood_str)
            confidence = mood_probabilities[predicted_mood_str]

        return MoodPredictionResult(
            text=text,
            predicted_mood=predicted_mood,
            confidence=round(confidence, 3),
            mood_probabilities=mood_probabilities
        )

    def create_mood_entry(
        self,
        student_id: str,
        text: str,
        sentiment_score: float,
        message_id: Optional[str] = None
    ) -> MoodEntry:
        """Create a mood entry from analysis"""
        mood_result = self.predict_mood(text, sentiment_score)

        return MoodEntry(
            student_id=student_id,
            mood=mood_result.predicted_mood,
            confidence=mood_result.confidence,
            sentiment_score=sentiment_score,
            message_id=message_id,
            triggers=self._extract_triggers(text)
        )

    def _extract_triggers(self, text: str) -> List[str]:
        """Extract potential mood triggers from text"""
        triggers = []
        text_lower = text.lower()

        trigger_keywords = {
            "exam": "exams",
            "test": "tests",
            "homework": "homework",
            "friend": "friends",
            "family": "family",
            "school": "school",
            "teacher": "teachers",
            "bully": "bullying",
            "parent": "parents",
            "grade": "grades",
            "competition": "competition",
            "peer pressure": "peer pressure"
        }

        for keyword, trigger in trigger_keywords.items():
            if keyword in text_lower:
                triggers.append(trigger)

        return triggers

    def generate_report(self, mood_history: MoodHistory, period_days: int = 7) -> MoodReport:
        """
        Generate comprehensive mood report

        Args:
            mood_history: Complete mood history for student
            period_days: Number of days to analyze

        Returns:
            Detailed mood analysis report
        """
        recent_entries = mood_history.get_recent_moods(period_days)

        if not recent_entries:
            return MoodReport(
                student_id=mood_history.student_id,
                period_days=period_days,
                total_entries=0,
                average_sentiment=0.0,
                dominant_mood="neutral",
                mood_distribution={},
                sentiment_trend="stable",
                recommendations=["Not enough data for analysis"]
            )

        # Calculate statistics
        total_entries = len(recent_entries)
        average_sentiment = sum(e.sentiment_score for e in recent_entries) / total_entries
        mood_distribution = mood_history.get_mood_distribution(period_days)
        dominant_mood = max(mood_distribution, key=mood_distribution.get)

        # Detect sentiment trend
        sentiment_trend = self._detect_sentiment_trend(recent_entries)

        # Detect concerning patterns
        concerning_patterns = mood_history.detect_concerning_patterns()

        # Generate recommendations
        recommendations = self._generate_recommendations(
            average_sentiment=average_sentiment,
            dominant_mood=dominant_mood,
            concerning_patterns=concerning_patterns,
            mood_distribution=mood_distribution
        )

        # Generate insights
        insights = self._generate_insights(
            recent_entries=recent_entries,
            mood_distribution=mood_distribution,
            average_sentiment=average_sentiment
        )

        # Determine if attention required
        requires_attention = (
            average_sentiment < -0.4
            or len(concerning_patterns) > 0
            or mood_distribution.get("stressed", 0) + mood_distribution.get("anxious", 0) > total_entries * 0.6
        )

        parent_notification_recommended = (
            average_sentiment < -0.6
            or "consistently_negative_sentiment" in concerning_patterns
            or "declining_mood_trend" in concerning_patterns
        )

        return MoodReport(
            student_id=mood_history.student_id,
            period_days=period_days,
            total_entries=total_entries,
            average_sentiment=round(average_sentiment, 3),
            dominant_mood=dominant_mood,
            mood_distribution=mood_distribution,
            sentiment_trend=sentiment_trend,
            concerning_patterns=concerning_patterns,
            recommendations=recommendations,
            requires_attention=requires_attention,
            parent_notification_recommended=parent_notification_recommended,
            insights=insights
        )

    def _detect_sentiment_trend(self, entries: List[MoodEntry]) -> str:
        """Detect if sentiment is improving, stable, or declining"""
        if len(entries) < 5:
            return "insufficient_data"

        # Split into two halves
        mid = len(entries) // 2
        first_half = entries[:mid]
        second_half = entries[mid:]

        avg_first = sum(e.sentiment_score for e in first_half) / len(first_half)
        avg_second = sum(e.sentiment_score for e in second_half) / len(second_half)

        diff = avg_second - avg_first

        if diff > 0.2:
            return "improving"
        elif diff < -0.2:
            return "declining"
        else:
            return "stable"

    def _generate_recommendations(
        self,
        average_sentiment: float,
        dominant_mood: str,
        concerning_patterns: List[str],
        mood_distribution: Dict[str, int]
    ) -> List[str]:
        """Generate personalized recommendations"""
        recommendations = []

        # Sentiment-based recommendations
        if average_sentiment < -0.5:
            recommendations.append("Consider engaging in mood-boosting activities")
            recommendations.append("Reach out to friends or family for support")

        # Mood-specific recommendations
        if dominant_mood in ["stressed", "anxious"]:
            recommendations.append("Practice stress-relief techniques (deep breathing, meditation)")
            recommendations.append("Break down tasks into smaller, manageable steps")

        if dominant_mood == "demotivated":
            recommendations.append("Set small, achievable goals to rebuild motivation")
            recommendations.append("Explore new interests or hobbies")

        # Pattern-based recommendations
        if "high_stress_anxiety" in concerning_patterns:
            recommendations.append("Consider time management strategies")
            recommendations.append("Monitor workload and seek help if overwhelmed")

        if "declining_mood_trend" in concerning_patterns:
            recommendations.append("Track triggers that affect mood negatively")
            recommendations.append("Increase social connections and support")

        if not recommendations:
            recommendations.append("Continue maintaining positive mental health habits")
            recommendations.append("Keep expressing thoughts and feelings")

        return recommendations

    def _generate_insights(
        self,
        recent_entries: List[MoodEntry],
        mood_distribution: Dict[str, int],
        average_sentiment: float
    ) -> List[str]:
        """Generate insights from mood data"""
        insights = []

        # Mood variety
        unique_moods = len(mood_distribution)
        if unique_moods <= 2:
            insights.append(f"Mood patterns show limited variety ({unique_moods} mood types)")
        elif unique_moods >= 5:
            insights.append(f"Experiencing diverse range of emotions ({unique_moods} mood types)")

        # Sentiment insight
        if average_sentiment > 0.3:
            insights.append("Overall emotional state is positive")
        elif average_sentiment < -0.3:
            insights.append("Overall emotional state shows negativity - support recommended")

        # Common triggers
        all_triggers = []
        for entry in recent_entries:
            all_triggers.extend(entry.triggers)

        if all_triggers:
            from collections import Counter
            common_triggers = Counter(all_triggers).most_common(3)
            trigger_names = [t[0] for t in common_triggers]
            insights.append(f"Common mood triggers: {', '.join(trigger_names)}")

        return insights


# Singleton instance
mood_predictor = MoodPredictionService()
