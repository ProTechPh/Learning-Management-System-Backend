from fastapi import APIRouter, Depends, HTTPException, status
from app.models.enrollment import EnrollmentCreate, EnrollmentResponse
from app.database import get_database
from app.dependencies import get_current_active_user
from app.utils.validators import validate_object_id
from app.services.progress_service import update_enrollment_progress, get_user_course_stats
from bson import ObjectId
from datetime import datetime
from typing import List

router = APIRouter()


@router.post("/courses/{course_id}/enroll", response_model=EnrollmentResponse, status_code=status.HTTP_201_CREATED)
async def enroll_in_course(
    course_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Enroll in a course"""
    course_object_id = validate_object_id(course_id, "Course ID")
    
    # Check if course exists and is published
    course = await db.courses.find_one({"_id": course_object_id})
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    if course.get("status") != "published":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Course is not available for enrollment"
        )
    
    # Check if already enrolled
    existing_enrollment = await db.enrollments.find_one({
        "user_id": current_user["_id"],
        "course_id": course_object_id
    })
    
    if existing_enrollment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already enrolled in this course"
        )
    
    # Create enrollment
    enrollment_dict = {
        "user_id": current_user["_id"],
        "course_id": course_object_id,
        "enrolled_at": datetime.utcnow(),
        "progress_percentage": 0.0,
        "completed_lessons": [],
        "status": "active",
        "last_accessed": datetime.utcnow()
    }
    
    result = await db.enrollments.insert_one(enrollment_dict)
    created_enrollment = await db.enrollments.find_one({"_id": result.inserted_id})
    
    created_enrollment["_id"] = str(created_enrollment["_id"])
    created_enrollment["user_id"] = str(created_enrollment["user_id"])
    created_enrollment["course_id"] = str(created_enrollment["course_id"])
    created_enrollment["completed_lessons"] = [str(lid) for lid in created_enrollment.get("completed_lessons", [])]
    
    return created_enrollment


@router.get("/enrollments/me", response_model=List[dict])
async def get_my_enrollments(
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Get current user's enrollments"""
    enrollments = await db.enrollments.find(
        {"user_id": current_user["_id"]}
    ).to_list(length=1000)
    
    result = []
    for enrollment in enrollments:
        # Get course details
        course = await db.courses.find_one({"_id": enrollment["course_id"]})
        if course:
            # Get instructor name
            instructor = await db.users.find_one({"_id": course["instructor_id"]})
            
            result.append({
                "enrollment_id": str(enrollment["_id"]),
                "course": {
                    "id": str(course["_id"]),
                    "title": course.get("title", ""),
                    "description": course.get("description", ""),
                    "thumbnail_url": course.get("thumbnail_url"),
                    "instructor_name": instructor.get("full_name", "") if instructor else ""
                },
                "enrolled_at": enrollment.get("enrolled_at"),
                "progress_percentage": enrollment.get("progress_percentage", 0.0),
                "status": enrollment.get("status", "active"),
                "last_accessed": enrollment.get("last_accessed")
            })
    
    return result


@router.delete("/enrollments/{enrollment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def unenroll_from_course(
    enrollment_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Unenroll from a course"""
    enrollment_object_id = validate_object_id(enrollment_id, "Enrollment ID")
    
    enrollment = await db.enrollments.find_one({"_id": enrollment_object_id})
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enrollment not found"
        )
    
    # Check if enrollment belongs to current user
    if str(enrollment["user_id"]) != str(current_user["_id"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    await db.enrollments.delete_one({"_id": enrollment_object_id})
    
    return None


@router.get("/courses/{course_id}/progress", response_model=dict)
async def get_course_progress(
    course_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Get detailed progress for a course"""
    course_object_id = validate_object_id(course_id, "Course ID")
    
    # Check if enrolled
    enrollment = await db.enrollments.find_one({
        "user_id": current_user["_id"],
        "course_id": course_object_id
    })
    
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Not enrolled in this course"
        )
    
    # Update progress
    await update_enrollment_progress(current_user["_id"], course_object_id, db)
    
    # Get detailed stats
    stats = await get_user_course_stats(current_user["_id"], course_object_id, db)
    
    return stats


@router.post("/enrollments/{enrollment_id}/update-progress", response_model=dict)
async def force_update_progress(
    enrollment_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Force update enrollment progress (recalculate)"""
    enrollment_object_id = validate_object_id(enrollment_id, "Enrollment ID")
    
    enrollment = await db.enrollments.find_one({"_id": enrollment_object_id})
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enrollment not found"
        )
    
    # Check permissions
    if str(enrollment["user_id"]) != str(current_user["_id"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Recalculate progress
    progress = await update_enrollment_progress(
        enrollment["user_id"],
        enrollment["course_id"],
        db
    )
    
    return {
        "message": "Progress updated",
        "progress_percentage": progress
    }

