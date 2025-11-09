"""
Student API Routes
Endpoints for student profile management
"""

from fastapi import APIRouter, HTTPException
from app.models.student import StudentRegistrationRequest, StudentUpdateRequest, StudentProfile
from app.services.memory_manager import memory_manager
from loguru import logger

router = APIRouter(prefix="/api/student", tags=["student"])


@router.post("/register", response_model=StudentProfile)
async def register_student(request: StudentRegistrationRequest):
    """
    Register a new student

    Creates student profile, initializes memory, and sets up data structures
    """
    try:
        # Create student profile
        profile = memory_manager.create_student_profile(
            name=request.name,
            age=request.age,
            grade=request.grade,
            gender=request.gender,
            country=request.country,
            state=request.state,
            city=request.city,
            parent_name=request.parent_name,
            parent_email=request.parent_email,
            parent_phone=request.parent_phone
        )

        logger.info(f"New student registered: {profile.student_id} - {profile.name}")

        return profile

    except Exception as e:
        logger.error(f"Error registering student: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{student_id}", response_model=StudentProfile)
async def get_student(student_id: str):
    """Get student profile"""
    try:
        profile = memory_manager.load_student_profile(student_id)

        if not profile:
            raise HTTPException(status_code=404, detail="Student not found")

        return profile

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting student: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{student_id}", response_model=StudentProfile)
async def update_student(student_id: str, request: StudentUpdateRequest):
    """Update student profile"""
    try:
        profile = memory_manager.load_student_profile(student_id)

        if not profile:
            raise HTTPException(status_code=404, detail="Student not found")

        # Update fields
        if request.name:
            profile.name = request.name
        if request.interests:
            profile.interests = request.interests
        if request.learning_style:
            profile.learning_style = request.learning_style
        if request.parent_email:
            profile.parent_email = request.parent_email
        if request.parent_phone:
            profile.parent_phone = request.parent_phone

        # Save updated profile
        memory_manager.save_student_profile(profile)

        logger.info(f"Updated student profile: {student_id}")

        return profile

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating student: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{student_id}/memory")
async def get_student_memory(student_id: str):
    """Get student memory (what system remembers about them)"""
    try:
        memory = memory_manager.load_student_memory(student_id)

        return memory.model_dump()

    except Exception as e:
        logger.error(f"Error getting student memory: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{student_id}/idea")
async def save_student_idea(student_id: str, idea: str, category: str = "general"):
    """
    Save a creative idea from student
    Implements requirement #7
    """
    try:
        memory_manager.add_student_idea(student_id, idea, category)

        return {"message": "Idea saved successfully", "idea": idea, "category": category}

    except Exception as e:
        logger.error(f"Error saving student idea: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/")
async def list_students():
    """List all registered students"""
    try:
        student_ids = memory_manager.get_all_students()

        students = []
        for student_id in student_ids:
            profile = memory_manager.load_student_profile(student_id)
            if profile:
                students.append({
                    "student_id": profile.student_id,
                    "name": profile.name,
                    "age": profile.age,
                    "grade": profile.grade,
                    "last_active": profile.last_active.isoformat()
                })

        return {"students": students, "total": len(students)}

    except Exception as e:
        logger.error(f"Error listing students: {e}")
        raise HTTPException(status_code=500, detail=str(e))
