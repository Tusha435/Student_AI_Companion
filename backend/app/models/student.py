"""
Student Data Models
Defines the structure for student profiles and related data
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class Gender(str, Enum):
    """Gender options"""
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
    PREFER_NOT_TO_SAY = "prefer_not_to_say"


class StudentProfile(BaseModel):
    """Complete student profile"""
    student_id: str = Field(..., description="Unique student identifier")
    name: str = Field(..., min_length=2, max_length=100)
    age: int = Field(..., ge=10, le=19, description="Student age (10-19)")
    grade: int = Field(..., ge=6, le=12, description="Grade level (6-12)")
    gender: Gender = Gender.PREFER_NOT_TO_SAY

    # Location Information
    country: str = Field(default="India", description="Country of residence")
    state: Optional[str] = Field(None, description="State/Province")
    city: Optional[str] = Field(None, description="City")

    # Contact Information (for parent notification)
    parent_name: Optional[str] = Field(None, description="Parent/Guardian name")
    parent_email: Optional[str] = Field(None, description="Parent email for notifications")
    parent_phone: Optional[str] = Field(None, description="Parent phone for emergency")

    # Profile Metadata
    created_at: datetime = Field(default_factory=datetime.now)
    last_active: datetime = Field(default_factory=datetime.now)

    # Student Preferences
    interests: List[str] = Field(default_factory=list, description="Student interests")
    learning_style: Optional[str] = Field(None, description="Preferred learning style")

    # Privacy Settings
    share_data_with_parents: bool = Field(default=True)
    enable_crisis_notifications: bool = Field(default=True)

    @validator('grade')
    def validate_grade(cls, v, values):
        """Validate grade is consistent with age"""
        if 'age' in values:
            # Typical age-grade relationship: age = grade + 5 (approx)
            expected_age_min = v + 4
            expected_age_max = v + 7
            if not (expected_age_min <= values['age'] <= expected_age_max):
                # Allow but don't enforce strictly
                pass
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "student_id": "STU001",
                "name": "Priya Sharma",
                "age": 14,
                "grade": 9,
                "gender": "female",
                "country": "India",
                "state": "Maharashtra",
                "city": "Mumbai",
                "parent_name": "Rajesh Sharma",
                "parent_email": "rajesh.sharma@email.com",
                "parent_phone": "+919876543210",
                "interests": ["science", "reading", "art"],
                "learning_style": "visual"
            }
        }


class StudentMemory(BaseModel):
    """Important information remembered about the student"""
    student_id: str

    # Extracted Information
    favorite_subjects: List[str] = Field(default_factory=list)
    hobbies: List[str] = Field(default_factory=list)
    friends_mentioned: List[str] = Field(default_factory=list)
    family_members: Dict[str, str] = Field(default_factory=dict)

    # Concerns & Challenges
    mentioned_concerns: List[str] = Field(default_factory=list)
    recurring_topics: List[str] = Field(default_factory=list)

    # Goals & Aspirations
    goals: List[str] = Field(default_factory=list)
    career_interests: List[str] = Field(default_factory=list)

    # Important Conversations
    key_conversations: List[Dict[str, Any]] = Field(default_factory=list)

    # Student Ideas (Requirement #7)
    creative_ideas: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Student's creative ideas and thoughts"
    )

    # Last Updated
    last_updated: datetime = Field(default_factory=datetime.now)

    def add_idea(self, idea: str, category: str = "general"):
        """Add a student idea to memory"""
        self.creative_ideas.append({
            "idea": idea,
            "category": category,
            "timestamp": datetime.now().isoformat(),
            "analyzed": False
        })
        self.last_updated = datetime.now()

    def add_concern(self, concern: str):
        """Add a concern to memory"""
        if concern not in self.mentioned_concerns:
            self.mentioned_concerns.append(concern)
            self.last_updated = datetime.now()


class StudentRegistrationRequest(BaseModel):
    """Request model for student registration"""
    name: str = Field(..., min_length=2, max_length=100)
    age: int = Field(..., ge=10, le=19)
    grade: int = Field(..., ge=6, le=12)
    gender: Gender = Gender.PREFER_NOT_TO_SAY
    country: str = "India"
    state: Optional[str] = None
    city: Optional[str] = None
    parent_name: Optional[str] = None
    parent_email: Optional[str] = None
    parent_phone: Optional[str] = None


class StudentUpdateRequest(BaseModel):
    """Request model for updating student profile"""
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    interests: Optional[List[str]] = None
    learning_style: Optional[str] = None
    parent_email: Optional[str] = None
    parent_phone: Optional[str] = None
