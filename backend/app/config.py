"""
Configuration Module
Handles all environment variables and application settings
"""

from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # OpenAI Configuration
    openai_api_key: str = ""
    openai_model: str = "gpt-4-turbo-preview"

    # Application Settings
    app_name: str = "Student AI Companion"
    app_version: str = "1.0.0"
    debug: bool = True
    host: str = "0.0.0.0"
    port: int = 8000

    # Data Paths
    data_dir: str = "./data"
    student_data_dir: str = "./data/students"
    chat_data_dir: str = "./data/chats"
    pdf_dir: str = "./data/pdfs"
    chroma_db_dir: str = "./data/chroma_db"

    # ML Models
    mood_model_path: str = "./ml_models/mood_classifier"
    sentiment_model: str = "distilbert-base-uncased-finetuned-sst-2-english"

    # Parent Notification (Email)
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    notification_from_email: str = "noreply@studentcompanion.com"

    # Parent Notification (SMS - Twilio)
    twilio_account_sid: Optional[str] = None
    twilio_auth_token: Optional[str] = None
    twilio_phone_number: Optional[str] = None

    # Indian Crisis Helplines
    crisis_helpline_vandrevala: str = "1860-2662-345"
    crisis_helpline_aasra: str = "9820466726"
    crisis_helpline_sneha: str = "044-24640050"
    crisis_helpline_childline: str = "1098"

    # ChromaDB Settings
    chroma_collection_name: str = "student_psychology_knowledge"
    embedding_model: str = "text-embedding-ada-002"

    # Security
    secret_key: str = "change-me-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Crisis Detection
    enable_parent_notification: bool = True
    crisis_keywords_threshold: float = 0.7

    # Engagement
    daily_thought_refresh_hour: int = 6

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Create data directories if they don't exist
def ensure_data_directories():
    """Create all necessary data directories"""
    settings = get_settings()
    directories = [
        settings.data_dir,
        settings.student_data_dir,
        settings.chat_data_dir,
        settings.pdf_dir,
        settings.chroma_db_dir,
        settings.mood_model_path,
    ]

    for directory in directories:
        os.makedirs(directory, exist_ok=True)


# Constants
SUPPORTED_GRADES = list(range(6, 13))  # Grades 6-12

MOOD_CATEGORIES = [
    "happy",
    "sad",
    "anxious",
    "stressed",
    "excited",
    "confused",
    "angry",
    "calm",
    "motivated",
    "demotivated"
]

# Indian Crisis Helplines
INDIAN_HELPLINES = {
    "Vandrevala Foundation": {
        "number": "1860-2662-345",
        "available": "24/7",
        "description": "Mental health support and crisis helpline"
    },
    "AASRA": {
        "number": "9820466726",
        "available": "24/7",
        "description": "Suicide prevention helpline"
    },
    "Sneha India": {
        "number": "044-24640050",
        "available": "24/7",
        "description": "Emotional support for suicide prevention"
    },
    "Childline India": {
        "number": "1098",
        "available": "24/7",
        "description": "Emergency helpline for children in distress"
    },
    "iCall": {
        "number": "9152987821",
        "available": "Mon-Sat, 8 AM - 10 PM",
        "description": "Psychosocial helpline by TISS"
    },
    "Fortis Stress Helpline": {
        "number": "8376804102",
        "available": "24/7",
        "description": "Mental health and stress management"
    }
}
