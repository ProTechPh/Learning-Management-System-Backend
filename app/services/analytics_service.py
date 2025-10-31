from bson import ObjectId
from datetime import datetime, timedelta
from typing import Dict, List


async def get_course_analytics(course_id: ObjectId, db) -> Dict:
    """Get analytics for a course"""
    # Basic stats
    total_enrollments = await db.enrollments.count_documents({"course_id": course_id})
    active_enrollments = await db.enrollments.count_documents({
        "course_id": course_id,
        "status": "active"
    })
    completed_enrollments = await db.enrollments.count_documents({
        "course_id": course_id,
        "status": "completed"
    })
    
    # Completion rate
    completion_rate = (completed_enrollments / total_enrollments * 100) if total_enrollments > 0 else 0
    
    # Average progress
    enrollments = await db.enrollments.find({"course_id": course_id}).to_list(length=10000)
    avg_progress = sum(e.get("progress_percentage", 0) for e in enrollments) / len(enrollments) if enrollments else 0
    
    # Assignment stats
    assignments = await db.assignments.find({"course_id": course_id}).to_list(length=1000)
    total_assignments = len(assignments)
    
    assignment_submissions = 0
    assignment_scores = []
    for assignment in assignments:
        submissions = await db.submissions.find({"assignment_id": assignment["_id"]}).to_list(length=10000)
        assignment_submissions += len(submissions)
        
        for sub in submissions:
            if sub.get("score") is not None and sub.get("max_score"):
                percentage = (sub["score"] / sub["max_score"] * 100)
                assignment_scores.append(percentage)
    
    avg_assignment_score = sum(assignment_scores) / len(assignment_scores) if assignment_scores else 0
    
    # Quiz stats
    quizzes = await db.quizzes.find({"course_id": course_id}).to_list(length=1000)
    total_quizzes = len(quizzes)
    
    quiz_attempts = 0
    quiz_scores = []
    quiz_pass_count = 0
    
    for quiz in quizzes:
        attempts = await db.quiz_attempts.find({"quiz_id": quiz["_id"]}).to_list(length=10000)
        quiz_attempts += len(attempts)
        
        for attempt in attempts:
            if attempt.get("score") is not None and attempt.get("max_score"):
                percentage = (attempt["score"] / attempt["max_score"] * 100)
                quiz_scores.append(percentage)
                if attempt.get("passed"):
                    quiz_pass_count += 1
    
    avg_quiz_score = sum(quiz_scores) / len(quiz_scores) if quiz_scores else 0
    quiz_pass_rate = (quiz_pass_count / quiz_attempts * 100) if quiz_attempts > 0 else 0
    
    # Discussion activity
    total_discussions = await db.discussions.count_documents({"course_id": course_id})
    
    # Recent activity (last 30 days)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    recent_enrollments = await db.enrollments.count_documents({
        "course_id": course_id,
        "enrolled_at": {"$gte": thirty_days_ago}
    })
    
    return {
        "course_id": str(course_id),
        "total_enrollments": total_enrollments,
        "active_enrollments": active_enrollments,
        "completed_enrollments": completed_enrollments,
        "completion_rate": round(completion_rate, 2),
        "average_progress": round(avg_progress, 2),
        "assignments": {
            "total": total_assignments,
            "total_submissions": assignment_submissions,
            "average_score": round(avg_assignment_score, 2)
        },
        "quizzes": {
            "total": total_quizzes,
            "total_attempts": quiz_attempts,
            "average_score": round(avg_quiz_score, 2),
            "pass_rate": round(quiz_pass_rate, 2)
        },
        "discussions": {
            "total": total_discussions
        },
        "recent_activity": {
            "enrollments_last_30_days": recent_enrollments
        }
    }


async def get_student_analytics(user_id: ObjectId, db) -> Dict:
    """Get analytics for a student"""
    # Enrollments
    total_enrollments = await db.enrollments.count_documents({"user_id": user_id})
    active_enrollments = await db.enrollments.count_documents({
        "user_id": user_id,
        "status": "active"
    })
    completed_courses = await db.enrollments.count_documents({
        "user_id": user_id,
        "status": "completed"
    })
    
    # Average progress across all courses
    enrollments = await db.enrollments.find({"user_id": user_id}).to_list(length=1000)
    avg_progress = sum(e.get("progress_percentage", 0) for e in enrollments) / len(enrollments) if enrollments else 0
    
    # Assignment stats
    all_submissions = await db.submissions.find({"student_id": user_id}).to_list(length=10000)
    total_submissions = len(all_submissions)
    
    graded_submissions = [s for s in all_submissions if s.get("score") is not None]
    assignment_scores = []
    for sub in graded_submissions:
        if sub.get("max_score"):
            percentage = (sub["score"] / sub["max_score"] * 100)
            assignment_scores.append(percentage)
    
    avg_assignment_score = sum(assignment_scores) / len(assignment_scores) if assignment_scores else 0
    
    # Quiz stats
    all_attempts = await db.quiz_attempts.find({"student_id": user_id}).to_list(length=10000)
    total_quiz_attempts = len(all_attempts)
    
    quiz_scores = []
    passed_quizzes = 0
    for attempt in all_attempts:
        if attempt.get("score") is not None and attempt.get("max_score"):
            percentage = (attempt["score"] / attempt["max_score"] * 100)
            quiz_scores.append(percentage)
            if attempt.get("passed"):
                passed_quizzes += 1
    
    avg_quiz_score = sum(quiz_scores) / len(quiz_scores) if quiz_scores else 0
    
    # Certificates
    certificates_earned = await db.certificates.count_documents({"user_id": user_id})
    
    # Discussion participation
    discussions_started = await db.discussions.count_documents({"user_id": user_id})
    
    return {
        "user_id": str(user_id),
        "enrollments": {
            "total": total_enrollments,
            "active": active_enrollments,
            "completed": completed_courses
        },
        "average_progress": round(avg_progress, 2),
        "assignments": {
            "total_submissions": total_submissions,
            "graded_submissions": len(graded_submissions),
            "average_score": round(avg_assignment_score, 2)
        },
        "quizzes": {
            "total_attempts": total_quiz_attempts,
            "average_score": round(avg_quiz_score, 2),
            "passed_count": passed_quizzes
        },
        "certificates_earned": certificates_earned,
        "discussion_participation": {
            "discussions_started": discussions_started
        }
    }


async def get_admin_dashboard_stats(db) -> Dict:
    """Get overall statistics for admin dashboard"""
    # User stats
    total_users = await db.users.count_documents({})
    total_students = await db.users.count_documents({"role": "student"})
    total_instructors = await db.users.count_documents({"role": "instructor"})
    
    # Course stats
    total_courses = await db.courses.count_documents({})
    published_courses = await db.courses.count_documents({"status": "published"})
    draft_courses = await db.courses.count_documents({"status": "draft"})
    
    # Enrollment stats
    total_enrollments = await db.enrollments.count_documents({})
    active_enrollments = await db.enrollments.count_documents({"status": "active"})
    
    # Recent activity (last 7 days)
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    new_users = await db.users.count_documents({"created_at": {"$gte": seven_days_ago}})
    new_enrollments = await db.enrollments.count_documents({"enrolled_at": {"$gte": seven_days_ago}})
    
    # Fetch recent enrollments as list of objects
    recent_enrollments_cursor = db.enrollments.find(
        {"enrolled_at": {"$gte": seven_days_ago}}
    ).sort("enrolled_at", -1).limit(50)
    recent_enrollments_list = await recent_enrollments_cursor.to_list(length=50)
    
    # Convert ObjectId to string for JSON serialization
    recent_enrollments = []
    for enrollment in recent_enrollments_list:
        recent_enrollments.append({
            "enrollment_id": str(enrollment["_id"]),
            "user_id": str(enrollment["user_id"]),
            "course_id": str(enrollment["course_id"]),
            "enrolled_at": enrollment["enrolled_at"].isoformat() if isinstance(enrollment.get("enrolled_at"), datetime) else str(enrollment.get("enrolled_at", "")),
            "status": enrollment.get("status", "active"),
            "progress_percentage": enrollment.get("progress_percentage", 0)
        })
    
    # Content stats
    total_lessons = await db.lessons.count_documents({})
    total_assignments = await db.assignments.count_documents({})
    total_quizzes = await db.quizzes.count_documents({})
    total_discussions = await db.discussions.count_documents({})
    
    return {
        # Top-level fields for backward compatibility
        "total_users": total_users,
        "total_courses": total_courses,
        "total_enrollments": total_enrollments,
        "active_students": active_enrollments,
        "recent_enrollments": recent_enrollments,  # List of recent enrollment objects
        # Detailed nested structure
        "users": {
            "total": total_users,
            "students": total_students,
            "instructors": total_instructors
        },
        "courses": {
            "total": total_courses,
            "published": published_courses,
            "draft": draft_courses
        },
        "enrollments": {
            "total": total_enrollments,
            "active": active_enrollments
        },
        "recent_activity": {
            "new_users_last_7_days": new_users,
            "new_enrollments_last_7_days": new_enrollments
        },
        "content": {
            "lessons": total_lessons,
            "assignments": total_assignments,
            "quizzes": total_quizzes,
            "discussions": total_discussions
        }
    }


async def get_instructor_courses_overview(instructor_id: ObjectId, db) -> List[Dict]:
    """Get overview of all courses for an instructor"""
    courses = await db.courses.find({"instructor_id": instructor_id}).to_list(length=1000)
    
    result = []
    for course in courses:
        enrollments_count = await db.enrollments.count_documents({"course_id": course["_id"]})
        
        # Calculate average progress
        enrollments = await db.enrollments.find({"course_id": course["_id"]}).to_list(length=10000)
        avg_progress = sum(e.get("progress_percentage", 0) for e in enrollments) / len(enrollments) if enrollments else 0
        
        # Count content
        lessons_count = await db.lessons.count_documents({"course_id": course["_id"]})
        assignments_count = await db.assignments.count_documents({"course_id": course["_id"]})
        quizzes_count = await db.quizzes.count_documents({"course_id": course["_id"]})
        
        result.append({
            "course_id": str(course["_id"]),
            "title": course.get("title", ""),
            "status": course.get("status", ""),
            "enrollments": enrollments_count,
            "average_progress": round(avg_progress, 2),
            "content": {
                "lessons": lessons_count,
                "assignments": assignments_count,
                "quizzes": quizzes_count
            }
        })
    
    return result

