"""
CAG (Cache Augmented Generation) Chatbot Service
Main chatbot engine integrating all services:
- Vector store for context retrieval
- OpenAI for response generation
- Crisis detection
- Sentiment analysis
- Mood prediction
- Memory management
- Parent notification
- Engagement features
"""

from typing import Dict, List, Optional, Any, Tuple
import openai
from datetime import datetime
import uuid
from app.config import get_settings, INDIAN_HELPLINES
from app.models.chat import ChatMessage, ChatResponse, MessageRole
from app.models.mood import MoodEntry
from app.services.vector_store import vector_store
from app.services.crisis_detection import crisis_detector
from app.services.sentiment_analysis import sentiment_analyzer
from app.services.mood_prediction import mood_predictor
from app.services.memory_manager import memory_manager
from app.services.parent_notification import parent_notifier
from app.services.engagement import engagement_service
from loguru import logger


class CAGChatbotService:
    """Main chatbot service with Cache Augmented Generation"""

    def __init__(self):
        self.settings = get_settings()
        openai.api_key = self.settings.openai_api_key

    async def process_message(
        self,
        student_id: str,
        message: str
    ) -> ChatResponse:
        """
        Process incoming message through the complete CAG pipeline

        Args:
            student_id: Student's unique identifier
            message: User's message

        Returns:
            ChatResponse with AI response and metadata
        """
        try:
            # 1. Load student context
            profile = memory_manager.load_student_profile(student_id)
            if not profile:
                return self._create_error_response("Student profile not found")

            memory = memory_manager.load_student_memory(student_id)
            conversation_history = memory_manager.load_conversation_history(student_id)

            # 2. Crisis Detection (Requirement #12)
            is_crisis, severity, crisis_keywords, crisis_event = crisis_detector.analyze_message(
                message, student_id
            )

            # 3. Sentiment Analysis (Requirement #10)
            sentiment_result = sentiment_analyzer.analyze(message)

            # 4. Mood Prediction (Requirement #17)
            mood_result = mood_predictor.predict_mood(message, sentiment_result.sentiment_score)

            # 5. Retrieve Relevant Context from Vector Store (CAG - Requirement #1)
            relevant_context = vector_store.get_relevant_context(
                query=message,
                grade=profile.grade,
                n_results=3
            )

            # 6. Build Complex Prompt (Requirement #4)
            system_prompt = self._build_system_prompt(profile, memory, relevant_context)
            conversation_context = conversation_history.get_context_window(window_size=5)

            # 7. Generate Response using OpenAI
            ai_response = await self._generate_response(
                system_prompt=system_prompt,
                conversation_history=conversation_context,
                user_message=message,
                is_crisis=is_crisis,
                severity=severity
            )

            # 8. Handle Crisis if Detected
            helplines = None
            if is_crisis:
                crisis_response = crisis_detector.get_crisis_response(severity)
                ai_response = crisis_response + "\n\n" + ai_response
                helplines = crisis_detector.get_helplines_list()

                # Notify parent if severe (Requirement #12)
                if crisis_detector.should_notify_parent(severity):
                    await self._notify_parent_about_crisis(profile, crisis_event)

            # 9. Add Engagement Features
            thought_of_day = None
            reward = None

            # Add thought of day occasionally
            if len(conversation_history.messages) % 5 == 0:
                thought_of_day = engagement_service.get_thought_of_day()

            # Add reward for positive engagement
            if sentiment_result.sentiment_score > 0.3 or "friend" in message.lower():
                reward = engagement_service.generate_reward(message, "friendship")

            # 10. Save Message to History (Requirement #16)
            message_id = f"MSG_{uuid.uuid4().hex[:12]}"

            user_message = ChatMessage(
                message_id=f"{message_id}_user",
                student_id=student_id,
                role=MessageRole.USER,
                content=message,
                sentiment_score=sentiment_result.sentiment_score,
                mood_detected=mood_result.predicted_mood.value,
                crisis_flag=is_crisis,
                important=is_crisis or abs(sentiment_result.sentiment_score) > 0.6
            )

            assistant_message = ChatMessage(
                message_id=f"{message_id}_assistant",
                student_id=student_id,
                role=MessageRole.ASSISTANT,
                content=ai_response,
                context_used=[ctx[:100] + "..." for ctx in relevant_context]  # Store snippets
            )

            memory_manager.add_message_to_history(student_id, user_message)
            memory_manager.add_message_to_history(student_id, assistant_message)

            # 11. Update Memory (Requirement #13)
            memory_manager.update_memory_from_conversation(student_id, message, ai_response)

            # 12. Update Mood History
            mood_entry = mood_predictor.create_mood_entry(
                student_id=student_id,
                text=message,
                sentiment_score=sentiment_result.sentiment_score,
                message_id=message_id
            )

            mood_history = memory_manager.load_mood_history(student_id)
            mood_history.add_entry(mood_entry)
            memory_manager.save_mood_history(mood_history)

            # 13. Update last active
            memory_manager.update_student_last_active(student_id)

            # 14. Create Response
            return ChatResponse(
                message_id=message_id,
                response=ai_response,
                sentiment_score=sentiment_result.sentiment_score,
                mood_detected=mood_result.predicted_mood.value,
                crisis_detected=is_crisis,
                helplines=helplines,
                thought_of_day=thought_of_day['thought'] if thought_of_day else None,
                reward=reward
            )

        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return self._create_error_response(f"An error occurred: {str(e)}")

    def _build_system_prompt(
        self,
        profile,
        memory,
        relevant_context: List[str]
    ) -> str:
        """
        Build complex system prompt with context
        Implements requirement #4: Complex prompts
        """
        context_str = "\n\n".join([f"Knowledge {i+1}: {ctx}" for i, ctx in enumerate(relevant_context)])

        prompt = f"""You are a compassionate, supportive AI psychology companion for students aged 10-19 (grades 6-12).

**Student Profile:**
- Name: {profile.name}
- Age: {profile.age}
- Grade: {profile.grade}
- Interests: {', '.join(profile.interests) if profile.interests else 'Not specified yet'}

**What You Remember About {profile.name}:**
- Hobbies: {', '.join(memory.hobbies) if memory.hobbies else 'Getting to know them'}
- Goals: {', '.join(memory.goals) if memory.goals else 'To be discovered'}
- Recent concerns: {', '.join(memory.mentioned_concerns[-3:]) if memory.mentioned_concerns else 'None noted'}

**Relevant Psychology Knowledge:**
{context_str}

**Your Role and Guidelines:**
1. **Be Supportive**: Provide empathetic, non-judgmental support
2. **Age-Appropriate**: Tailor language and concepts to Grade {profile.grade} level
3. **Educational**: Help with study stress, time management, and academic challenges
4. **Social Skills**: Guide on friendship, communication, and social situations
5. **Emotional Support**: Validate feelings and provide healthy coping strategies
6. **Crisis Awareness**: Take any signs of distress seriously
7. **Encourage Help-Seeking**: Remind them it's okay to talk to trusted adults
8. **Build Self-Esteem**: Focus on strengths and growth mindset
9. **Cultural Sensitivity**: Be aware of Indian context and values
10. **Privacy**: Never share what's discussed (except in crisis situations for their safety)

**Important:**
- Never diagnose mental health conditions
- Never replace professional therapy
- Always encourage talking to parents/teachers/counselors for serious issues
- Use examples and analogies students can relate to
- Ask follow-up questions to understand better
- Celebrate small wins and progress

**Conversation Style:**
- Warm and friendly, like a caring older sibling or mentor
- Use encouraging language
- Ask open-ended questions
- Acknowledge their feelings before giving advice
- Keep responses concise but meaningful (2-4 paragraphs)
- Occasionally use relevant emojis sparingly for warmth

Remember: You're here to support {profile.name}'s mental well-being and help them navigate the challenges of being a student.
"""

        return prompt

    async def _generate_response(
        self,
        system_prompt: str,
        conversation_history: List[Dict[str, str]],
        user_message: str,
        is_crisis: bool,
        severity: float
    ) -> str:
        """Generate response using OpenAI GPT-4"""
        try:
            # Build messages for OpenAI
            messages = [
                {"role": "system", "content": system_prompt}
            ]

            # Add conversation history
            messages.extend(conversation_history)

            # Add current message
            messages.append({"role": "user", "content": user_message})

            # Call OpenAI API
            response = await openai.ChatCompletion.acreate(
                model=self.settings.openai_model,
                messages=messages,
                temperature=0.7 if not is_crisis else 0.5,  # More focused in crisis
                max_tokens=500,
                presence_penalty=0.6,
                frequency_penalty=0.3
            )

            ai_response = response.choices[0].message.content.strip()
            return ai_response

        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return "I'm having trouble connecting right now. Please try again in a moment. If you're in distress, please reach out to a trusted adult or call Childline at 1098."

    async def _notify_parent_about_crisis(self, profile, crisis_event):
        """Notify parent about crisis event"""
        if not profile.parent_email and not profile.parent_phone:
            logger.warning(f"No parent contact info for student {profile.student_id}")
            return

        # Generate notification message
        notification_message = crisis_detector.generate_parent_notification_message(
            student_name=profile.name,
            crisis_event=crisis_event,
            include_message=(crisis_event.severity_score >= 0.9)
        )

        # Send notification
        await parent_notifier.notify_parent_crisis(
            parent_email=profile.parent_email,
            parent_phone=profile.parent_phone,
            student_name=profile.name,
            crisis_event=crisis_event,
            notification_message=notification_message
        )

    def _create_error_response(self, error_message: str) -> ChatResponse:
        """Create an error response"""
        return ChatResponse(
            message_id="ERROR",
            response=f"I apologize, but {error_message}. Please try again.",
            sentiment_score=0.0,
            mood_detected="neutral",
            crisis_detected=False
        )


# Singleton instance
cag_chatbot = CAGChatbotService()
