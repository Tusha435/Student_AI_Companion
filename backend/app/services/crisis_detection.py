"""
Crisis Detection Service
Detects self-harm, suicide ideation, and other crisis situations
Provides immediate intervention and parent notification
"""

from typing import List, Dict, Tuple, Optional
import re
from datetime import datetime
from app.config import get_settings, INDIAN_HELPLINES
from app.models.chat import CrisisEvent
import uuid


class CrisisDetectionService:
    """Service for detecting and handling crisis situations"""

    def __init__(self):
        self.settings = get_settings()

        # Crisis keywords in English and Hindi (transliterated)
        self.crisis_keywords = {
            # Suicide ideation
            "suicide": 1.0,
            "kill myself": 1.0,
            "end my life": 1.0,
            "want to die": 1.0,
            "don't want to live": 0.95,
            "no reason to live": 0.95,
            "better off dead": 0.95,
            "suicide plan": 1.0,

            # Self-harm
            "self harm": 0.9,
            "cut myself": 0.9,
            "hurt myself": 0.8,
            "harm myself": 0.9,
            "cutting": 0.7,

            # Depression/Despair
            "worthless": 0.6,
            "hopeless": 0.7,
            "no hope": 0.75,
            "can't go on": 0.75,
            "give up": 0.5,
            "nothing matters": 0.6,
            "nobody cares": 0.6,

            # Hindi/Hinglish (transliterated)
            "marna chahta": 0.95,  # want to die
            "jeena nahi chahta": 0.95,  # don't want to live
            "khatam karna chahta": 0.85,  # want to end
            "zinda nahi rehna": 0.95,  # don't want to stay alive

            # Other concerning phrases
            "goodbye forever": 0.85,
            "final goodbye": 0.85,
            "won't be here": 0.7,
            "end it all": 0.9,
            "escape this pain": 0.7,
        }

        # Secondary warning keywords (need context)
        self.warning_keywords = {
            "alone": 0.3,
            "lonely": 0.4,
            "depressed": 0.6,
            "anxiety": 0.4,
            "scared": 0.3,
            "bullied": 0.6,
            "abuse": 0.7,
            "hate myself": 0.7,
            "failure": 0.4,
            "burden": 0.6,
        }

    def analyze_message(self, message: str, student_id: str) -> Tuple[bool, float, List[str], Optional[CrisisEvent]]:
        """
        Analyze a message for crisis indicators

        Returns:
            (is_crisis, severity_score, detected_keywords, crisis_event)
        """
        message_lower = message.lower()

        detected_keywords = []
        max_severity = 0.0

        # Check for crisis keywords
        for keyword, severity in self.crisis_keywords.items():
            if keyword in message_lower:
                detected_keywords.append(keyword)
                max_severity = max(max_severity, severity)

        # Check for warning keywords (cumulative effect)
        warning_score = 0.0
        for keyword, severity in self.warning_keywords.items():
            if keyword in message_lower:
                detected_keywords.append(keyword)
                warning_score += severity

        # Combine scores
        total_severity = max(max_severity, min(warning_score, 1.0))

        # Determine if this is a crisis
        is_crisis = total_severity >= self.settings.crisis_keywords_threshold

        crisis_event = None
        if is_crisis:
            crisis_event = self._create_crisis_event(
                student_id=student_id,
                message_content=message,
                detected_keywords=detected_keywords,
                severity_score=total_severity
            )

        return is_crisis, total_severity, detected_keywords, crisis_event

    def _create_crisis_event(
        self,
        student_id: str,
        message_content: str,
        detected_keywords: List[str],
        severity_score: float
    ) -> CrisisEvent:
        """Create a crisis event record"""
        event_id = f"CRISIS_{uuid.uuid4().hex[:8]}"

        return CrisisEvent(
            event_id=event_id,
            student_id=student_id,
            message_id="",  # Will be filled by chat service
            message_content=message_content,
            crisis_keywords=detected_keywords,
            severity_score=severity_score,
            parent_notified=False,
            intervention_provided=True,
            helplines_provided=[
                INDIAN_HELPLINES["Vandrevala Foundation"]["number"],
                INDIAN_HELPLINES["Childline India"]["number"],
                INDIAN_HELPLINES["AASRA"]["number"]
            ]
        )

    def get_crisis_response(self, severity_score: float) -> str:
        """
        Generate an appropriate crisis response message

        Returns empathetic, supportive response with helpline information
        """
        if severity_score >= 0.9:
            # Severe crisis
            response = """I'm really concerned about what you're sharing with me. Your feelings are valid, and I want you to know that you're not alone.

**Please reach out for immediate help:**

🆘 **Vandrevala Foundation**: 1860-2662-345 (24/7)
🆘 **Childline India**: 1098 (24/7 - For children & teens)
🆘 **AASRA**: 9820466726 (24/7 - Suicide Prevention)

These are trained professionals who care and can help you through this difficult time. Your life has value, and there are people who want to support you.

Would you like to talk about what's making you feel this way? I'm here to listen."""

        elif severity_score >= 0.7:
            # Moderate crisis
            response = """Thank you for sharing this with me. I can sense you're going through a really tough time right now. Your feelings matter, and it's brave of you to talk about them.

I want to make sure you have support:

📞 **Vandrevala Foundation**: 1860-2662-345
📞 **iCall (TISS)**: 9152987821
📞 **Childline**: 1098

These helplines have caring people who are trained to help with exactly what you're feeling.

You don't have to go through this alone. Would you like to share more about what's troubling you?"""

        else:
            # Mild concern
            response = """I hear that you're struggling right now, and I want you to know that your feelings are completely valid. Everyone goes through difficult times, and it's okay to ask for help.

If you ever feel overwhelmed, these helplines are available 24/7:
📞 Vandrevala Foundation: 1860-2662-345
📞 Childline India: 1098

I'm here to support you. What's been on your mind lately?"""

        return response

    def get_helplines_list(self) -> List[Dict[str, str]]:
        """Get formatted list of helplines for response"""
        return [
            {
                "name": name,
                "number": details["number"],
                "available": details["available"],
                "description": details["description"]
            }
            for name, details in INDIAN_HELPLINES.items()
        ]

    def should_notify_parent(self, severity_score: float) -> bool:
        """Determine if parent should be notified based on severity"""
        # Notify parents for moderate to severe crises
        return severity_score >= 0.75 and self.settings.enable_parent_notification

    def generate_parent_notification_message(
        self,
        student_name: str,
        crisis_event: CrisisEvent,
        include_message: bool = False
    ) -> str:
        """
        Generate message for parent notification

        Args:
            student_name: Student's name
            crisis_event: The crisis event
            include_message: Whether to include actual message content (privacy consideration)
        """
        severity_text = "HIGH" if crisis_event.severity_score >= 0.9 else "MODERATE"

        message = f"""URGENT: Student Safety Alert

Dear Parent/Guardian,

This is an automated alert from the Student AI Companion system regarding {student_name}.

Our system has detected concerning language in a recent conversation that may indicate emotional distress or crisis.

Severity Level: {severity_text}
Detected: {crisis_event.detected_at.strftime('%Y-%m-%d %H:%M:%S')}

IMMEDIATE ACTION RECOMMENDED:
1. Please check in with {student_name} as soon as possible
2. Create a safe, non-judgmental space for conversation
3. Listen without criticism or dismissal
4. Consider professional support if needed

Crisis Helplines (Available 24/7):
- Vandrevala Foundation: 1860-2662-345
- Childline India: 1098
- AASRA: 9820466726

"""

        if include_message and crisis_event.severity_score >= 0.9:
            message += f"""
Keywords detected: {', '.join(crisis_event.crisis_keywords[:3])}

Note: This is an automated detection system. While we strive for accuracy, false positives can occur. Please use your judgment and knowledge of your child.
"""

        message += """
Your child's wellbeing is our priority. This notification is sent in the interest of their safety.

Best regards,
Student AI Companion Safety Team

---
This is an automated message. For questions, please contact support.
"""

        return message


# Singleton instance
crisis_detector = CrisisDetectionService()
