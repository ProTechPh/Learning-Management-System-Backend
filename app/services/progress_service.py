from bson import ObjectId
from datetime import datetime


async def calculate_course_progress(user_id: ObjectId, course_id: ObjectId, db) -> float:
    """Calculate user's progress in a course"""
    enrollment = await db.enrollments.find_one({
        "user_id": user_id,
        "course_id": course_id
    })
    
    if not enrollment:
        return 0.0
    
    # Count total lessons
    total_lessons = await db.lessons.count_documents({"course_id": course_id})
    
    if total_lessons == 0:
        return 0.0
    
    # Count completed lessons
    completed_count = len(enrollment.get("completed_lessons", []))
    
    # Calculate progress percentage
    progress = (completed_count / total_lessons) * 100
    
    return round(progress, 2)


async def update_enrollment_progress(user_id: ObjectId, course_id: ObjectId, db):
    """Update enrollment progress"""
    progress = await calculate_course_progress(user_id, course_id, db)
    
    await db.enrollments.update_one(
        {"user_id": user_id, "course_id": course_id},
        {
            "$set": {
                "progress_percentage": progress,
                "last_accessed": datetime.utcnow()
            }
        }
    )
    
    # Check if course is completed
    if progress >= 100:
        await db.enrollments.update_one(
            {"user_id": user_id, "course_id": course_id},
            {"$set": {"status": "completed"}}
        )
    
    return progress


async def get_user_course_stats(user_id: ObjectId, course_id: ObjectId, db) -> dict:
    """Get detailed user stats for a course"""
    enrollment = await db.enrollments.find_one({
        "user_id": user_id,
        "course_id": course_id
    })
    
    if not enrollment:
        return {}
    
    # Lesson progress
    total_lessons = await db.lessons.count_documents({"course_id": course_id})
    completed_lessons = len(enrollment.get("completed_lessons", []))
    
    # Assignment stats
    total_assignments = await db.assignments.count_documents({"course_id": course_id})
    submitted_assignments = await db.submissions.count_documents({
        "student_id": user_id,
        "assignment_id": {"$in": await get_course_assignment_ids(course_id, db)}
    })
    
    # Quiz stats
    total_quizzes = await db.quizzes.count_documents({"course_id": course_id})
    completed_quizzes = await db.quiz_attempts.count_documents({
        "student_id": user_id,
        "quiz_id": {"$in": await get_course_quiz_ids(course_id, db)},
        "submitted_at": {"$ne": None}
    })
    
    return {
        "progress_percentage": enrollment.get("progress_percentage", 0.0),
        "lessons": {
            "total": total_lessons,
            "completed": completed_lessons
        },
        "assignments": {
            "total": total_assignments,
            "submitted": submitted_assignments
        },
        "quizzes": {
            "total": total_quizzes,
            "completed": completed_quizzes
        },
        "enrolled_at": enrollment.get("enrolled_at"),
        "last_accessed": enrollment.get("last_accessed"),
        "status": enrollment.get("status", "active")
    }


async def get_course_assignment_ids(course_id: ObjectId, db) -> list:
    """Get all assignment IDs for a course"""
    assignments = await db.assignments.find(
        {"course_id": course_id},
        {"_id": 1}
    ).to_list(length=1000)
    
    return [assignment["_id"] for assignment in assignments]


async def get_course_quiz_ids(course_id: ObjectId, db) -> list:
    """Get all quiz IDs for a course"""
    quizzes = await db.quizzes.find(
        {"course_id": course_id},
        {"_id": 1}
    ).to_list(length=1000)
    
    return [quiz["_id"] for quiz in quizzes]

