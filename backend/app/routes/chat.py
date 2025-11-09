"""
Chat API Routes
Endpoints for chat interactions
"""

from fastapi import APIRouter, HTTPException
from app.models.chat import ChatRequest, ChatResponse
from app.services.cag_chatbot import cag_chatbot
from app.services.memory_manager import memory_manager
from loguru import logger

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/message", response_model=ChatResponse)
async def send_message(request: ChatRequest):
    """
    Send a message and get AI response

    This endpoint processes the message through the complete CAG pipeline:
    - Crisis detection
    - Sentiment analysis
    - Mood prediction
    - Context retrieval
    - AI response generation
    """
    try:
        # Verify student exists
        profile = memory_manager.load_student_profile(request.student_id)
        if not profile:
            raise HTTPException(status_code=404, detail="Student not found")

        # Process message
        response = await cag_chatbot.process_message(
            student_id=request.student_id,
            message=request.message
        )

        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in send_message: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{student_id}")
async def get_chat_history(student_id: str, limit: int = 20):
    """Get chat history for a student"""
    try:
        history = memory_manager.load_conversation_history(student_id)

        if not history:
            return {"student_id": student_id, "messages": []}

        messages = history.get_recent_messages(limit)

        return {
            "student_id": student_id,
            "messages": [msg.model_dump() for msg in messages],
            "total_messages": history.total_messages,
            "average_sentiment": history.average_sentiment
        }

    except Exception as e:
        logger.error(f"Error getting chat history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/history/{student_id}")
async def clear_chat_history(student_id: str):
    """Clear chat history for a student (use with caution)"""
    try:
        from app.models.chat import ConversationHistory

        # Create new empty history
        new_history = ConversationHistory(student_id=student_id)
        memory_manager.save_conversation_history(new_history)

        return {"message": "Chat history cleared successfully"}

    except Exception as e:
        logger.error(f"Error clearing chat history: {e}")
        raise HTTPException(status_code=500, detail=str(e))
