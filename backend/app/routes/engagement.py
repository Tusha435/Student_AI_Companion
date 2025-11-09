"""
Engagement API Routes
Endpoints for engagement features (thought of day, rewards, etc.)
"""

from fastapi import APIRouter, HTTPException
from app.services.engagement import engagement_service
from loguru import logger

router = APIRouter(prefix="/api/engagement", tags=["engagement"])


@router.get("/thought-of-day")
async def get_thought_of_day():
    """
    Get daily thought/quote
    Implements requirement #11
    """
    try:
        thought = engagement_service.get_thought_of_day()
        return thought

    except Exception as e:
        logger.error(f"Error getting thought of day: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/fun-fact")
async def get_fun_fact():
    """Get a fun fact to keep students entertained"""
    try:
        fact = engagement_service.get_fun_fact()
        return {"fun_fact": fact}

    except Exception as e:
        logger.error(f"Error getting fun fact: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/brain-teaser")
async def get_brain_teaser():
    """Get a brain teaser puzzle"""
    try:
        teaser = engagement_service.get_brain_teaser()
        return teaser

    except Exception as e:
        logger.error(f"Error getting brain teaser: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/reward/{reward_type}")
async def get_reward(reward_type: str, context: str = ""):
    """
    Get a reward (friendship advice, innovation idea, or general advice)
    Implements requirement #8
    """
    try:
        valid_types = ["friendship", "innovation", "general"]
        if reward_type not in valid_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid reward type. Must be one of: {', '.join(valid_types)}"
            )

        reward = engagement_service.generate_reward(context, reward_type)
        return reward

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating reward: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/motivation")
async def get_motivational_content(context: str = "general"):
    """
    Get motivational content to maintain competitiveness
    Implements requirement #9
    """
    try:
        content = engagement_service.get_motivational_content(context)
        return content

    except Exception as e:
        logger.error(f"Error getting motivational content: {e}")
        raise HTTPException(status_code=500, detail=str(e))
