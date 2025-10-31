from fastapi import APIRouter, Depends, HTTPException, status, Query
from app.models.course import CourseCreate, CourseResponse, CourseUpdate
from app.database import get_database
from app.dependencies import get_current_active_user, require_instructor
from app.utils.validators import validate_object_id
from bson import ObjectId
from datetime import datetime
from typing import List, Optional

router = APIRouter()


@router.post("/courses", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
async def create_course(
    course: CourseCreate,
    current_user: dict = Depends(require_instructor),
    db=Depends(get_database)
):
    """Create a new course (instructor/admin only)"""
    course_dict = course.model_dump()
    course_dict["instructor_id"] = current_user["_id"]
    course_dict["created_at"] = datetime.utcnow()
    course_dict["updated_at"] = datetime.utcnow()
    
    result = await db.courses.insert_one(course_dict)
    created_course = await db.courses.find_one({"_id": result.inserted_id})
    
    # Create response with proper field mapping
    course_response = {**created_course}
    course_response["instructor_name"] = current_user.get("full_name", "")
    course_response["id"] = str(course_response["_id"])
    course_response["_id"] = str(course_response["_id"])
    course_response["instructor_id"] = str(course_response["instructor_id"])
    course_response["total_lessons"] = 0
    course_response["total_enrollments"] = 0
    
    return course_response


@router.get("/courses", response_model=List[CourseResponse])
async def list_courses(
    skip: int = 0,
    limit: int = 10,
    status_filter: Optional[str] = Query(None, alias="status"),
    category: Optional[str] = None,
    search: Optional[str] = None,
    db=Depends(get_database)
):
    """List all courses with optional filters"""
    query = {}
    
    if status_filter:
        query["status"] = status_filter
    
    if category:
        query["category"] = category
    
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}}
        ]
    
    courses = await db.courses.find(query).skip(skip).limit(limit).to_list(length=limit)
    
    # Enrich with instructor names and counts
    course_responses = []
    for course in courses:
        instructor = await db.users.find_one({"_id": course["instructor_id"]})
        
        # Create response with proper field mapping
        course_response = {**course}
        course_response["instructor_name"] = instructor.get("full_name", "") if instructor else ""
        
        # Count lessons
        lesson_count = await db.lessons.count_documents({"course_id": course["_id"]})
        course_response["total_lessons"] = lesson_count
        
        # Count enrollments
        enrollment_count = await db.enrollments.count_documents({"course_id": course["_id"]})
        course_response["total_enrollments"] = enrollment_count
        
        course_response["id"] = str(course_response["_id"])
        course_response["_id"] = str(course_response["_id"])
        course_response["instructor_id"] = str(course_response["instructor_id"])
        
        course_responses.append(course_response)
    
    return course_responses


@router.get("/courses/{course_id}", response_model=CourseResponse)
async def get_course(
    course_id: str,
    db=Depends(get_database)
):
    """Get course by ID"""
    course_object_id = validate_object_id(course_id, "Course ID")
    
    course = await db.courses.find_one({"_id": course_object_id})
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    # Create response with proper field mapping
    course_response = {**course}
    
    # Add instructor name
    instructor = await db.users.find_one({"_id": course["instructor_id"]})
    course_response["instructor_name"] = instructor.get("full_name", "") if instructor else ""
    
    # Count lessons
    lesson_count = await db.lessons.count_documents({"course_id": course["_id"]})
    course_response["total_lessons"] = lesson_count
    
    # Count enrollments
    enrollment_count = await db.enrollments.count_documents({"course_id": course["_id"]})
    course_response["total_enrollments"] = enrollment_count
    
    course_response["id"] = str(course_response["_id"])
    course_response["_id"] = str(course_response["_id"])
    course_response["instructor_id"] = str(course_response["instructor_id"])
    
    return course_response


@router.put("/courses/{course_id}", response_model=CourseResponse)
async def update_course(
    course_id: str,
    course_update: CourseUpdate,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Update course (instructor/admin only)"""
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
    
    update_data = course_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    update_data["updated_at"] = datetime.utcnow()
    
    await db.courses.update_one(
        {"_id": course_object_id},
        {"$set": update_data}
    )
    
    updated_course = await db.courses.find_one({"_id": course_object_id})
    
    # Create response with proper field mapping
    course_response = {**updated_course}
    
    # Add instructor name
    instructor = await db.users.find_one({"_id": updated_course["instructor_id"]})
    course_response["instructor_name"] = instructor.get("full_name", "") if instructor else ""
    
    # Count lessons and enrollments
    lesson_count = await db.lessons.count_documents({"course_id": updated_course["_id"]})
    course_response["total_lessons"] = lesson_count
    
    enrollment_count = await db.enrollments.count_documents({"course_id": updated_course["_id"]})
    course_response["total_enrollments"] = enrollment_count
    
    course_response["id"] = str(course_response["_id"])
    course_response["_id"] = str(course_response["_id"])
    course_response["instructor_id"] = str(course_response["instructor_id"])
    
    return course_response


@router.delete("/courses/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_course(
    course_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Delete course (admin only or course instructor)"""
    course_object_id = validate_object_id(course_id, "Course ID")
    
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
    
    # Delete related data
    await db.lessons.delete_many({"course_id": course_object_id})
    await db.enrollments.delete_many({"course_id": course_object_id})
    await db.assignments.delete_many({"course_id": course_object_id})
    await db.quizzes.delete_many({"course_id": course_object_id})
    await db.discussions.delete_many({"course_id": course_object_id})
    
    await db.courses.delete_one({"_id": course_object_id})
    
    return None


@router.get("/courses/{course_id}/students", response_model=List[dict])
async def get_course_students(
    course_id: str,
    current_user: dict = Depends(require_instructor),
    db=Depends(get_database)
):
    """Get list of enrolled students (instructor/admin only)"""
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
    
    # Get enrollments
    enrollments = await db.enrollments.find({"course_id": course_object_id}).to_list(length=1000)
    
    students = []
    for enrollment in enrollments:
        user = await db.users.find_one({"_id": enrollment["user_id"]})
        if user:
            students.append({
                "id": str(user["_id"]),
                "full_name": user.get("full_name", ""),
                "email": user.get("email", ""),
                "enrolled_at": enrollment.get("enrolled_at"),
                "progress_percentage": enrollment.get("progress_percentage", 0.0),
                "status": enrollment.get("status", "active")
            })
    
    return students

