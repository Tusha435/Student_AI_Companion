"""
Sentiment Analysis Service
Uses transformer models to analyze sentiment and emotional tone of messages
"""

from typing import Dict, Optional
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import torch
from app.config import get_settings
from app.models.mood import SentimentAnalysisResult
from loguru import logger


class SentimentAnalysisService:
    """Service for analyzing sentiment using transformers"""

    def __init__(self):
        self.settings = get_settings()
        self.model = None
        self.tokenizer = None
        self.sentiment_pipeline = None
        self._initialize_model()

    def _initialize_model(self):
        """Initialize the sentiment analysis model"""
        try:
            logger.info(f"Loading sentiment model: {self.settings.sentiment_model}")

            # Use HuggingFace pipeline for sentiment analysis
            self.sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model=self.settings.sentiment_model,
                device=0 if torch.cuda.is_available() else -1  # Use GPU if available
            )

            logger.info("Sentiment analysis model loaded successfully")

        except Exception as e:
            logger.error(f"Failed to load sentiment model: {e}")
            logger.warning("Sentiment analysis will use fallback method")
            self.sentiment_pipeline = None

    def analyze(self, text: str) -> SentimentAnalysisResult:
        """
        Analyze sentiment of text

        Returns:
            SentimentAnalysisResult with score from -1 (negative) to 1 (positive)
        """
        if not text or not text.strip():
            return SentimentAnalysisResult(
                text=text,
                sentiment_score=0.0,
                sentiment_label="neutral",
                confidence=0.0
            )

        try:
            if self.sentiment_pipeline:
                return self._analyze_with_transformer(text)
            else:
                return self._analyze_with_fallback(text)

        except Exception as e:
            logger.error(f"Error in sentiment analysis: {e}")
            return self._analyze_with_fallback(text)

    def _analyze_with_transformer(self, text: str) -> SentimentAnalysisResult:
        """Analyze using transformer model"""
        # Truncate text if too long
        max_length = 512
        if len(text) > max_length:
            text = text[:max_length]

        result = self.sentiment_pipeline(text)[0]

        # Convert to -1 to 1 scale
        label = result['label'].lower()
        confidence = result['score']

        if 'positive' in label:
            sentiment_score = confidence
            sentiment_label = "positive"
        elif 'negative' in label:
            sentiment_score = -confidence
            sentiment_label = "negative"
        else:
            sentiment_score = 0.0
            sentiment_label = "neutral"

        return SentimentAnalysisResult(
            text=text,
            sentiment_score=round(sentiment_score, 3),
            sentiment_label=sentiment_label,
            confidence=round(confidence, 3)
        )

    def _analyze_with_fallback(self, text: str) -> SentimentAnalysisResult:
        """
        Fallback sentiment analysis using keyword matching
        Used when transformer model is not available
        """
        text_lower = text.lower()

        # Positive keywords
        positive_keywords = {
            'happy', 'joy', 'excited', 'great', 'awesome', 'wonderful',
            'love', 'excellent', 'amazing', 'fantastic', 'good', 'better',
            'best', 'positive', 'glad', 'grateful', 'thankful', 'blessed',
            'proud', 'motivated', 'confident', 'hopeful', 'optimistic'
        }

        # Negative keywords
        negative_keywords = {
            'sad', 'unhappy', 'depressed', 'anxious', 'worried', 'stressed',
            'angry', 'hate', 'terrible', 'awful', 'bad', 'worse', 'worst',
            'negative', 'disappointed', 'upset', 'frustrated', 'annoyed',
            'scared', 'afraid', 'nervous', 'lonely', 'alone', 'hopeless',
            'worthless', 'failure', 'scared', 'fear'
        }

        # Count matches
        positive_count = sum(1 for word in positive_keywords if word in text_lower)
        negative_count = sum(1 for word in negative_keywords if word in text_lower)

        total = positive_count + negative_count

        if total == 0:
            return SentimentAnalysisResult(
                text=text,
                sentiment_score=0.0,
                sentiment_label="neutral",
                confidence=0.5
            )

        # Calculate score
        sentiment_score = (positive_count - negative_count) / total
        confidence = min(total / 5.0, 1.0)  # More keywords = higher confidence

        if sentiment_score > 0.2:
            sentiment_label = "positive"
        elif sentiment_score < -0.2:
            sentiment_label = "negative"
        else:
            sentiment_label = "neutral"

        return SentimentAnalysisResult(
            text=text,
            sentiment_score=round(sentiment_score, 3),
            sentiment_label=sentiment_label,
            confidence=round(confidence, 3)
        )

    def analyze_batch(self, texts: list[str]) -> list[SentimentAnalysisResult]:
        """Analyze sentiment for multiple texts"""
        return [self.analyze(text) for text in texts]

    def get_emotional_tone(self, sentiment_score: float) -> str:
        """
        Get emotional tone description from sentiment score

        Args:
            sentiment_score: Score from -1 to 1

        Returns:
            Descriptive emotional tone
        """
        if sentiment_score >= 0.6:
            return "very positive"
        elif sentiment_score >= 0.2:
            return "positive"
        elif sentiment_score >= -0.2:
            return "neutral"
        elif sentiment_score >= -0.6:
            return "negative"
        else:
            return "very negative"


# Singleton instance
sentiment_analyzer = SentimentAnalysisService()
