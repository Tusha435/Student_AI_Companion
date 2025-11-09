"""
Analytics API Routes
Endpoints for mood analysis and reports
Implements requirement #18: Early reports based on mood
"""

from fastapi import APIRouter, HTTPException
from app.services.memory_manager import memory_manager
from app.services.mood_prediction import mood_predictor
from loguru import logger

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/mood/{student_id}")
async def get_mood_history(student_id: str, days: int = 7):
    """Get mood history for a student"""
    try:
        mood_history = memory_manager.load_mood_history(student_id)

        recent_moods = mood_history.get_recent_moods(days)

        return {
            "student_id": student_id,
            "period_days": days,
            "moods": [mood.model_dump() for mood in recent_moods],
            "total_entries": len(recent_moods),
            "mood_distribution": mood_history.get_mood_distribution(days),
            "average_sentiment": mood_history.get_average_sentiment(days)
        }

    except Exception as e:
        logger.error(f"Error getting mood history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/report/{student_id}")
async def generate_mood_report(student_id: str, period_days: int = 7):
    """
    Generate comprehensive mood analysis report
    Implements requirement #18
    """
    try:
        # Verify student exists
        profile = memory_manager.load_student_profile(student_id)
        if not profile:
            raise HTTPException(status_code=404, detail="Student not found")

        # Load mood history
        mood_history = memory_manager.load_mood_history(student_id)

        # Generate report
        report = mood_predictor.generate_report(mood_history, period_days)

        return report.model_dump()

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sentiment/{student_id}")
async def get_sentiment_trends(student_id: str, days: int = 7):
    """Get sentiment trends over time"""
    try:
        mood_history = memory_manager.load_mood_history(student_id)
        recent_moods = mood_history.get_recent_moods(days)

        # Extract sentiment scores over time
        sentiment_timeline = [
            {
                "timestamp": mood.timestamp.isoformat(),
                "sentiment_score": mood.sentiment_score,
                "mood": mood.mood.value
            }
            for mood in recent_moods
        ]

        average_sentiment = mood_history.get_average_sentiment(days)
        concerning_patterns = mood_history.detect_concerning_patterns()

        return {
            "student_id": student_id,
            "period_days": days,
            "sentiment_timeline": sentiment_timeline,
            "average_sentiment": average_sentiment,
            "concerning_patterns": concerning_patterns,
            "total_data_points": len(recent_moods)
        }

    except Exception as e:
        logger.error(f"Error getting sentiment trends: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/dashboard/{student_id}")
async def get_analytics_dashboard(student_id: str):
    """Get comprehensive analytics dashboard data"""
    try:
        # Load data
        profile = memory_manager.load_student_profile(student_id)
        if not profile:
            raise HTTPException(status_code=404, detail="Student not found")

        conversation_history = memory_manager.load_conversation_history(student_id)
        mood_history = memory_manager.load_mood_history(student_id)

        # Get 7-day report
        report = mood_predictor.generate_report(mood_history, period_days=7)

        return {
            "student_name": profile.name,
            "last_active": profile.last_active.isoformat(),
            "total_conversations": conversation_history.total_messages,
            "average_sentiment": conversation_history.average_sentiment,
            "crisis_events": conversation_history.crisis_events,
            "mood_report": report.model_dump(),
            "requires_attention": report.requires_attention,
            "parent_notification_recommended": report.parent_notification_recommended
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting dashboard data: {e}")
        raise HTTPException(status_code=500, detail=str(e))
