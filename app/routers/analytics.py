from fastapi import APIRouter, Depends, HTTPException, status
from app.database import get_database
from app.dependencies import get_current_active_user, require_instructor, require_admin
from app.utils.validators import validate_object_id
from app.services.analytics_service import (
    get_course_analytics,
    get_student_analytics,
    get_admin_dashboard_stats,
    get_instructor_courses_overview
)
from bson import ObjectId
from typing import Dict

router = APIRouter()


@router.get("/analytics/courses/{course_id}", response_model=Dict)
async def get_course_analytics_endpoint(
    course_id: str,
    current_user: dict = Depends(require_instructor),
    db=Depends(get_database)
):
    """Get analytics for a course (instructor/admin only)"""
    course_object_id = validate_object_id(course_id, "Course ID")
    
    # Check if course exists
    course = await db.courses.find_one({"_id": course_object_id})
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    # Check permissions
    if (current_user["role"] != "admin" and 
        str(course["instructor_id"]) != str(current_user["_id"])):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    analytics = await get_course_analytics(course_object_id, db)
    
    return analytics


@router.get("/analytics/students/{user_id}", response_model=Dict)
async def get_student_analytics_endpoint(
    user_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Get analytics for a student"""
    user_object_id = validate_object_id(user_id, "User ID")
    
    # Check permissions (user can view their own, instructor/admin can view any)
    if (current_user["role"] not in ["instructor", "admin"] and 
        str(current_user["_id"]) != user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Check if user exists
    user = await db.users.find_one({"_id": user_object_id})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    analytics = await get_student_analytics(user_object_id, db)
    
    return analytics


@router.get("/analytics/dashboard", response_model=Dict)
async def get_admin_dashboard(
    current_user: dict = Depends(require_admin),
    db=Depends(get_database)
):
    """Get admin dashboard statistics (admin only)"""
    stats = await get_admin_dashboard_stats(db)
    
    return stats


@router.get("/analytics/instructor/courses", response_model=list)
async def get_instructor_courses_stats(
    current_user: dict = Depends(require_instructor),
    db=Depends(get_database)
):
    """Get overview of instructor's courses (instructor/admin only)"""
    overview = await get_instructor_courses_overview(current_user["_id"], db)
    
    return overview


@router.get("/analytics/me", response_model=Dict)
async def get_my_analytics(
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Get current user's analytics"""
    analytics = await get_student_analytics(current_user["_id"], db)
    
    return analytics

