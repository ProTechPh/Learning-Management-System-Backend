from fastapi import APIRouter, Depends, HTTPException, status
from app.models.lesson import LessonCreate, LessonResponse, LessonUpdate
from app.database import get_database
from app.dependencies import get_current_active_user, require_instructor
from app.utils.validators import validate_object_id
from bson import ObjectId
from datetime import datetime
from typing import List

router = APIRouter()


async def check_course_access(course_id: ObjectId, user: dict, db) -> dict:
    """Check if user has access to course"""
    course = await db.courses.find_one({"_id": course_id})
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    return course


async def check_instructor_permission(course: dict, user: dict):
    """Check if user is course instructor or admin"""
    if (user["role"] != "admin" and 
        str(course["instructor_id"]) != str(user["_id"])):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )


@router.post("/courses/{course_id}/lessons", response_model=LessonResponse, status_code=status.HTTP_201_CREATED)
async def create_lesson(
    course_id: str,
    lesson: LessonCreate,
    current_user: dict = Depends(require_instructor),
    db=Depends(get_database)
):
    """Create a new lesson (instructor/admin only)"""
    course_object_id = validate_object_id(course_id, "Course ID")
    
    course = await check_course_access(course_object_id, current_user, db)
    await check_instructor_permission(course, current_user)
    
    lesson_dict = lesson.model_dump(exclude={"course_id"})
    lesson_dict["course_id"] = course_object_id
    lesson_dict["attachments"] = []
    lesson_dict["created_at"] = datetime.utcnow()
    lesson_dict["updated_at"] = datetime.utcnow()
    
    result = await db.lessons.insert_one(lesson_dict)
    created_lesson = await db.lessons.find_one({"_id": result.inserted_id})
    
    created_lesson["_id"] = str(created_lesson["_id"])
    created_lesson["course_id"] = str(created_lesson["course_id"])
    
    return created_lesson


@router.get("/courses/{course_id}/lessons", response_model=List[LessonResponse])
async def list_lessons(
    course_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """List all lessons in a course"""
    course_object_id = validate_object_id(course_id, "Course ID")
    
    course = await check_course_access(course_object_id, current_user, db)
    
    # Check if user is enrolled or is instructor/admin
    if current_user["role"] not in ["instructor", "admin"]:
        enrollment = await db.enrollments.find_one({
            "user_id": current_user["_id"],
            "course_id": course_object_id
        })
        if not enrollment and course.get("status") != "published":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You must be enrolled in this course"
            )
    
    lessons = await db.lessons.find({"course_id": course_object_id}).sort("order", 1).to_list(length=1000)
    
    for lesson in lessons:
        lesson["_id"] = str(lesson["_id"])
        lesson["course_id"] = str(lesson["course_id"])
    
    return lessons


@router.get("/lessons/{lesson_id}", response_model=LessonResponse)
async def get_lesson(
    lesson_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Get lesson by ID"""
    lesson_object_id = validate_object_id(lesson_id, "Lesson ID")
    
    lesson = await db.lessons.find_one({"_id": lesson_object_id})
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )
    
    course = await db.courses.find_one({"_id": lesson["course_id"]})
    
    # Check access
    if current_user["role"] not in ["instructor", "admin"]:
        if not lesson.get("is_preview", False):
            enrollment = await db.enrollments.find_one({
                "user_id": current_user["_id"],
                "course_id": lesson["course_id"]
            })
            if not enrollment:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You must be enrolled in this course"
                )
    
    lesson["_id"] = str(lesson["_id"])
    lesson["course_id"] = str(lesson["course_id"])
    
    return lesson


@router.put("/lessons/{lesson_id}", response_model=LessonResponse)
async def update_lesson(
    lesson_id: str,
    lesson_update: LessonUpdate,
    current_user: dict = Depends(require_instructor),
    db=Depends(get_database)
):
    """Update lesson (instructor/admin only)"""
    lesson_object_id = validate_object_id(lesson_id, "Lesson ID")
    
    lesson = await db.lessons.find_one({"_id": lesson_object_id})
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )
    
    course = await db.courses.find_one({"_id": lesson["course_id"]})
    await check_instructor_permission(course, current_user)
    
    update_data = lesson_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    update_data["updated_at"] = datetime.utcnow()
    
    await db.lessons.update_one(
        {"_id": lesson_object_id},
        {"$set": update_data}
    )
    
    updated_lesson = await db.lessons.find_one({"_id": lesson_object_id})
    updated_lesson["_id"] = str(updated_lesson["_id"])
    updated_lesson["course_id"] = str(updated_lesson["course_id"])
    
    return updated_lesson


@router.delete("/lessons/{lesson_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_lesson(
    lesson_id: str,
    current_user: dict = Depends(require_instructor),
    db=Depends(get_database)
):
    """Delete lesson (instructor/admin only)"""
    lesson_object_id = validate_object_id(lesson_id, "Lesson ID")
    
    lesson = await db.lessons.find_one({"_id": lesson_object_id})
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )
    
    course = await db.courses.find_one({"_id": lesson["course_id"]})
    await check_instructor_permission(course, current_user)
    
    await db.lessons.delete_one({"_id": lesson_object_id})
    
    return None


@router.post("/lessons/{lesson_id}/complete", status_code=status.HTTP_200_OK)
async def mark_lesson_complete(
    lesson_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Mark lesson as completed"""
    lesson_object_id = validate_object_id(lesson_id, "Lesson ID")
    
    lesson = await db.lessons.find_one({"_id": lesson_object_id})
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )
    
    # Check enrollment
    enrollment = await db.enrollments.find_one({
        "user_id": current_user["_id"],
        "course_id": lesson["course_id"]
    })
    
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You must be enrolled in this course"
        )
    
    # Add lesson to completed lessons if not already there
    if lesson_object_id not in enrollment.get("completed_lessons", []):
        await db.enrollments.update_one(
            {"_id": enrollment["_id"]},
            {
                "$addToSet": {"completed_lessons": lesson_object_id},
                "$set": {"last_accessed": datetime.utcnow()}
            }
        )
        
        # Recalculate progress
        total_lessons = await db.lessons.count_documents({"course_id": lesson["course_id"]})
        completed_count = len(enrollment.get("completed_lessons", [])) + 1
        progress = (completed_count / total_lessons * 100) if total_lessons > 0 else 0
        
        await db.enrollments.update_one(
            {"_id": enrollment["_id"]},
            {"$set": {"progress_percentage": progress}}
        )
        
        return {"message": "Lesson marked as complete", "progress_percentage": progress}
    
    return {"message": "Lesson already completed", "progress_percentage": enrollment.get("progress_percentage", 0)}

