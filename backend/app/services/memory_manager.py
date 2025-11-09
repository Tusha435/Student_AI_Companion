"""
Memory Manager Service
Manages student profiles, conversation history, and important context using JSON storage
Implements requirement #13: Store important details (name, address, country) using JSON
"""

from typing import Optional, Dict, Any, List
import json
import os
from datetime import datetime
from pathlib import Path
from app.config import get_settings
from app.models.student import StudentProfile, StudentMemory
from app.models.chat import ConversationHistory, ChatMessage
from app.models.mood import MoodHistory
from loguru import logger
import uuid


class MemoryManagerService:
    """Service for managing student data and conversation memory"""

    def __init__(self):
        self.settings = get_settings()
        self._ensure_directories()

    def _ensure_directories(self):
        """Ensure all data directories exist"""
        os.makedirs(self.settings.student_data_dir, exist_ok=True)
        os.makedirs(self.settings.chat_data_dir, exist_ok=True)

    # ==================== Student Profile Management ====================

    def save_student_profile(self, profile: StudentProfile) -> bool:
        """Save student profile to JSON file"""
        try:
            file_path = self._get_student_profile_path(profile.student_id)
            with open(file_path, 'w') as f:
                json.dump(profile.model_dump(), f, indent=2, default=str)
            logger.info(f"Saved profile for student {profile.student_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to save student profile: {e}")
            return False

    def load_student_profile(self, student_id: str) -> Optional[StudentProfile]:
        """Load student profile from JSON file"""
        try:
            file_path = self._get_student_profile_path(student_id)
            if not os.path.exists(file_path):
                logger.warning(f"Profile not found for student {student_id}")
                return None

            with open(file_path, 'r') as f:
                data = json.load(f)
                # Convert string dates back to datetime
                if 'created_at' in data and isinstance(data['created_at'], str):
                    data['created_at'] = datetime.fromisoformat(data['created_at'])
                if 'last_active' in data and isinstance(data['last_active'], str):
                    data['last_active'] = datetime.fromisoformat(data['last_active'])

                return StudentProfile(**data)
        except Exception as e:
            logger.error(f"Failed to load student profile: {e}")
            return None

    def update_student_last_active(self, student_id: str):
        """Update last active timestamp for student"""
        profile = self.load_student_profile(student_id)
        if profile:
            profile.last_active = datetime.now()
            self.save_student_profile(profile)

    def create_student_profile(self, **kwargs) -> StudentProfile:
        """Create a new student profile"""
        student_id = f"STU_{uuid.uuid4().hex[:8].upper()}"
        profile = StudentProfile(student_id=student_id, **kwargs)
        self.save_student_profile(profile)

        # Initialize memory and history
        self.save_student_memory(StudentMemory(student_id=student_id))
        self.save_conversation_history(ConversationHistory(student_id=student_id))
        self.save_mood_history(MoodHistory(student_id=student_id))

        return profile

    # ==================== Student Memory Management ====================

    def save_student_memory(self, memory: StudentMemory) -> bool:
        """Save student memory to JSON file"""
        try:
            file_path = self._get_student_memory_path(memory.student_id)
            with open(file_path, 'w') as f:
                json.dump(memory.model_dump(), f, indent=2, default=str)
            return True
        except Exception as e:
            logger.error(f"Failed to save student memory: {e}")
            return False

    def load_student_memory(self, student_id: str) -> StudentMemory:
        """Load student memory from JSON file"""
        try:
            file_path = self._get_student_memory_path(student_id)
            if not os.path.exists(file_path):
                return StudentMemory(student_id=student_id)

            with open(file_path, 'r') as f:
                data = json.load(f)
                if 'last_updated' in data and isinstance(data['last_updated'], str):
                    data['last_updated'] = datetime.fromisoformat(data['last_updated'])
                return StudentMemory(**data)
        except Exception as e:
            logger.error(f"Failed to load student memory: {e}")
            return StudentMemory(student_id=student_id)

    def update_memory_from_conversation(
        self,
        student_id: str,
        message: str,
        response: str
    ):
        """
        Extract and update important information from conversation
        Implements intelligent memory extraction
        """
        memory = self.load_student_memory(student_id)
        message_lower = message.lower()

        # Extract interests/hobbies
        hobby_keywords = {
            'like', 'love', 'enjoy', 'hobby', 'interest', 'passion',
            'favorite', 'fun', 'play', 'read', 'watch'
        }
        if any(keyword in message_lower for keyword in hobby_keywords):
            # This is a simplified extraction; in production, use NLP
            potential_hobbies = self._extract_entities(message, ['activity', 'hobby'])
            for hobby in potential_hobbies:
                if hobby not in memory.hobbies:
                    memory.hobbies.append(hobby)

        # Extract concerns
        concern_keywords = {
            'worried', 'concerned', 'anxious', 'stressed', 'problem',
            'issue', 'difficult', 'hard', 'struggle', 'challenging'
        }
        if any(keyword in message_lower for keyword in concern_keywords):
            memory.add_concern(message[:100])  # Store first 100 chars

        # Save updated memory
        memory.last_updated = datetime.now()
        self.save_student_memory(memory)

    def add_student_idea(self, student_id: str, idea: str, category: str = "general"):
        """Add a creative idea from student (Requirement #7)"""
        memory = self.load_student_memory(student_id)
        memory.add_idea(idea, category)
        self.save_student_memory(memory)

    # ==================== Conversation History Management ====================

    def save_conversation_history(self, history: ConversationHistory) -> bool:
        """Save conversation history to JSON file"""
        try:
            file_path = self._get_conversation_history_path(history.student_id)
            # Convert to dict for JSON serialization
            history_dict = history.model_dump()
            with open(file_path, 'w') as f:
                json.dump(history_dict, f, indent=2, default=str)
            return True
        except Exception as e:
            logger.error(f"Failed to save conversation history: {e}")
            return False

    def load_conversation_history(self, student_id: str) -> ConversationHistory:
        """Load conversation history from JSON file"""
        try:
            file_path = self._get_conversation_history_path(student_id)
            if not os.path.exists(file_path):
                return ConversationHistory(student_id=student_id)

            with open(file_path, 'r') as f:
                data = json.load(f)

                # Convert string dates back to datetime
                if 'created_at' in data and isinstance(data['created_at'], str):
                    data['created_at'] = datetime.fromisoformat(data['created_at'])
                if 'last_updated' in data and isinstance(data['last_updated'], str):
                    data['last_updated'] = datetime.fromisoformat(data['last_updated'])

                # Convert message timestamps
                if 'messages' in data:
                    for msg in data['messages']:
                        if 'timestamp' in msg and isinstance(msg['timestamp'], str):
                            msg['timestamp'] = datetime.fromisoformat(msg['timestamp'])

                return ConversationHistory(**data)
        except Exception as e:
            logger.error(f"Failed to load conversation history: {e}")
            return ConversationHistory(student_id=student_id)

    def add_message_to_history(
        self,
        student_id: str,
        message: ChatMessage
    ):
        """Add a message to conversation history"""
        history = self.load_conversation_history(student_id)
        history.add_message(message)
        self.save_conversation_history(history)

    # ==================== Mood History Management ====================

    def save_mood_history(self, mood_history: MoodHistory) -> bool:
        """Save mood history to JSON file"""
        try:
            file_path = self._get_mood_history_path(mood_history.student_id)
            with open(file_path, 'w') as f:
                json.dump(mood_history.model_dump(), f, indent=2, default=str)
            return True
        except Exception as e:
            logger.error(f"Failed to save mood history: {e}")
            return False

    def load_mood_history(self, student_id: str) -> MoodHistory:
        """Load mood history from JSON file"""
        try:
            file_path = self._get_mood_history_path(student_id)
            if not os.path.exists(file_path):
                return MoodHistory(student_id=student_id)

            with open(file_path, 'r') as f:
                data = json.load(f)

                # Convert timestamps
                if 'created_at' in data and isinstance(data['created_at'], str):
                    data['created_at'] = datetime.fromisoformat(data['created_at'])
                if 'last_updated' in data and isinstance(data['last_updated'], str):
                    data['last_updated'] = datetime.fromisoformat(data['last_updated'])

                # Convert entry timestamps
                if 'entries' in data:
                    for entry in data['entries']:
                        if 'timestamp' in entry and isinstance(entry['timestamp'], str):
                            entry['timestamp'] = datetime.fromisoformat(entry['timestamp'])

                return MoodHistory(**data)
        except Exception as e:
            logger.error(f"Failed to load mood history: {e}")
            return MoodHistory(student_id=student_id)

    # ==================== Helper Methods ====================

    def _get_student_profile_path(self, student_id: str) -> str:
        """Get file path for student profile"""
        return os.path.join(
            self.settings.student_data_dir,
            f"{student_id}_profile.json"
        )

    def _get_student_memory_path(self, student_id: str) -> str:
        """Get file path for student memory"""
        return os.path.join(
            self.settings.student_data_dir,
            f"{student_id}_memory.json"
        )

    def _get_conversation_history_path(self, student_id: str) -> str:
        """Get file path for conversation history"""
        return os.path.join(
            self.settings.chat_data_dir,
            f"{student_id}_conversations.json"
        )

    def _get_mood_history_path(self, student_id: str) -> str:
        """Get file path for mood history"""
        return os.path.join(
            self.settings.chat_data_dir,
            f"{student_id}_mood.json"
        )

    def _extract_entities(self, text: str, entity_types: List[str]) -> List[str]:
        """
        Extract entities from text (simplified)
        In production, use spaCy or similar NLP library
        """
        # Simplified entity extraction
        entities = []
        # TODO: Implement proper NER
        return entities

    def get_all_students(self) -> List[str]:
        """Get list of all student IDs"""
        try:
            files = os.listdir(self.settings.student_data_dir)
            student_ids = [
                f.replace('_profile.json', '')
                for f in files
                if f.endswith('_profile.json')
            ]
            return student_ids
        except Exception as e:
            logger.error(f"Failed to list students: {e}")
            return []


# Singleton instance
memory_manager = MemoryManagerService()
