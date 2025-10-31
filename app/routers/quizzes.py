from fastapi import APIRouter, Depends, HTTPException, status
from app.models.quiz import (
    QuizCreate, QuizResponse, QuizUpdate, QuizResponseStudent,
    QuizAttemptCreate, QuizAttemptResponse
)
from app.database import get_database
from app.dependencies import get_current_active_user, require_instructor
from app.utils.validators import validate_object_id
from app.services.quiz_service import grade_quiz, calculate_passing_status
from bson import ObjectId
from datetime import datetime
from typing import List

router = APIRouter()


@router.post("/courses/{course_id}/quizzes", response_model=QuizResponse, status_code=status.HTTP_201_CREATED)
async def create_quiz(
    course_id: str,
    quiz: QuizCreate,
    current_user: dict = Depends(require_instructor),
    db=Depends(get_database)
):
    """Create a new quiz (instructor/admin only)"""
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
    
    quiz_dict = quiz.model_dump(exclude={"course_id"})
    quiz_dict["course_id"] = course_object_id
    quiz_dict["created_by"] = current_user["_id"]
    quiz_dict["created_at"] = datetime.utcnow()
    quiz_dict["updated_at"] = datetime.utcnow()
    
    # Calculate total points
    total_points = sum(q.points for q in quiz.questions)
    
    result = await db.quizzes.insert_one(quiz_dict)
    created_quiz = await db.quizzes.find_one({"_id": result.inserted_id})
    
    created_quiz["total_points"] = total_points
    created_quiz["_id"] = str(created_quiz["_id"])
    created_quiz["course_id"] = str(created_quiz["course_id"])
    created_quiz["created_by"] = str(created_quiz["created_by"])
    
    return created_quiz


@router.get("/courses/{course_id}/quizzes", response_model=List[QuizResponseStudent])
async def list_quizzes(
    course_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """List all quizzes in a course"""
    course_object_id = validate_object_id(course_id, "Course ID")
    
    # Check if enrolled or instructor/admin
    if current_user["role"] not in ["instructor", "admin"]:
        enrollment = await db.enrollments.find_one({
            "user_id": current_user["_id"],
            "course_id": course_object_id
        })
        if not enrollment:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You must be enrolled in this course"
            )
    
    quizzes = await db.quizzes.find({"course_id": course_object_id}).to_list(length=1000)
    
    result = []
    for quiz in quizzes:
        # Calculate total points
        total_points = sum(q["points"] for q in quiz.get("questions", []))
        question_count = len(quiz.get("questions", []))
        
        result.append({
            "_id": str(quiz["_id"]),
            "course_id": str(quiz["course_id"]),
            "title": quiz.get("title", ""),
            "description": quiz.get("description"),
            "instructions": quiz.get("instructions"),
            "time_limit_minutes": quiz.get("time_limit_minutes"),
            "passing_score": quiz.get("passing_score", 70.0),
            "max_attempts": quiz.get("max_attempts", 1),
            "show_correct_answers": quiz.get("show_correct_answers", True),
            "randomize_questions": quiz.get("randomize_questions", False),
            "total_points": total_points,
            "question_count": question_count,
            "created_at": quiz.get("created_at")
        })
    
    return result


@router.get("/quizzes/{quiz_id}", response_model=dict)
async def get_quiz(
    quiz_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Get quiz details (students get questions without answers)"""
    quiz_object_id = validate_object_id(quiz_id, "Quiz ID")
    
    quiz = await db.quizzes.find_one({"_id": quiz_object_id})
    if not quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz not found"
        )
    
    # Check enrollment for students
    if current_user["role"] not in ["instructor", "admin"]:
        enrollment = await db.enrollments.find_one({
            "user_id": current_user["_id"],
            "course_id": quiz["course_id"]
        })
        if not enrollment:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You must be enrolled in this course"
            )
    
    # Check if user is instructor/admin for full details
    course = await db.courses.find_one({"_id": quiz["course_id"]})
    is_instructor = (current_user["role"] == "admin" or 
                     str(course.get("instructor_id")) == str(current_user["_id"]))
    
    quiz["_id"] = str(quiz["_id"])
    quiz["course_id"] = str(quiz["course_id"])
    quiz["created_by"] = str(quiz["created_by"])
    
    # Calculate total points
    total_points = sum(q["points"] for q in quiz.get("questions", []))
    quiz["total_points"] = total_points
    
    # Remove correct answers for students
    if not is_instructor:
        for question in quiz.get("questions", []):
            question.pop("correct_answer", None)
    
    # Get user's attempts
    attempts = await db.quiz_attempts.find({
        "quiz_id": quiz_object_id,
        "student_id": current_user["_id"]
    }).to_list(length=100)
    
    quiz["user_attempts"] = len(attempts)
    quiz["max_attempts"] = quiz.get("max_attempts", 1)
    quiz["attempts_remaining"] = max(0, quiz["max_attempts"] - len(attempts))
    
    return quiz


@router.post("/quizzes/{quiz_id}/submit", response_model=QuizAttemptResponse)
async def submit_quiz(
    quiz_id: str,
    attempt: QuizAttemptCreate,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Submit quiz answers and get results"""
    quiz_object_id = validate_object_id(quiz_id, "Quiz ID")
    
    quiz = await db.quizzes.find_one({"_id": quiz_object_id})
    if not quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz not found"
        )
    
    # Check enrollment
    enrollment = await db.enrollments.find_one({
        "user_id": current_user["_id"],
        "course_id": quiz["course_id"]
    })
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You must be enrolled in this course"
        )
    
    # Check max attempts
    existing_attempts = await db.quiz_attempts.count_documents({
        "quiz_id": quiz_object_id,
        "student_id": current_user["_id"]
    })
    
    if existing_attempts >= quiz.get("max_attempts", 1):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum attempts reached"
        )
    
    # Grade quiz
    from app.models.quiz import QuizQuestion
    questions = [QuizQuestion(**q) for q in quiz.get("questions", [])]
    grading_result = grade_quiz(questions, attempt.answers)
    
    # Calculate if passed
    passed = calculate_passing_status(
        grading_result["score"],
        grading_result["max_score"],
        quiz.get("passing_score", 70.0)
    )
    
    # Create attempt record
    attempt_dict = {
        "quiz_id": quiz_object_id,
        "student_id": current_user["_id"],
        "answers": [answer.model_dump() for answer in attempt.answers],
        "score": grading_result["score"],
        "max_score": grading_result["max_score"],
        "passed": passed,
        "started_at": datetime.utcnow(),
        "submitted_at": datetime.utcnow(),
        "time_taken_minutes": None  # Could be calculated if we track start time
    }
    
    result = await db.quiz_attempts.insert_one(attempt_dict)
    created_attempt = await db.quiz_attempts.find_one({"_id": result.inserted_id})
    
    percentage = (grading_result["score"] / grading_result["max_score"] * 100) if grading_result["max_score"] > 0 else 0
    
    response = {
        "_id": str(created_attempt["_id"]),
        "quiz_id": str(created_attempt["quiz_id"]),
        "student_id": str(created_attempt["student_id"]),
        "score": created_attempt["score"],
        "max_score": created_attempt["max_score"],
        "percentage": round(percentage, 2),
        "passed": created_attempt["passed"],
        "submitted_at": created_attempt["submitted_at"],
        "time_taken_minutes": created_attempt.get("time_taken_minutes")
    }
    
    # Include answers if show_correct_answers is enabled
    if quiz.get("show_correct_answers", True):
        response["answers"] = grading_result["results"]
    
    return response


@router.get("/quizzes/{quiz_id}/results", response_model=List[QuizAttemptResponse])
async def get_quiz_results(
    quiz_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Get user's quiz results/attempts"""
    quiz_object_id = validate_object_id(quiz_id, "Quiz ID")
    
    quiz = await db.quizzes.find_one({"_id": quiz_object_id})
    if not quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz not found"
        )
    
    # Get user's attempts
    attempts = await db.quiz_attempts.find({
        "quiz_id": quiz_object_id,
        "student_id": current_user["_id"]
    }).sort("submitted_at", -1).to_list(length=100)
    
    result = []
    for attempt in attempts:
        percentage = (attempt["score"] / attempt["max_score"] * 100) if attempt["max_score"] > 0 else 0
        
        result.append({
            "_id": str(attempt["_id"]),
            "quiz_id": str(attempt["quiz_id"]),
            "student_id": str(attempt["student_id"]),
            "score": attempt["score"],
            "max_score": attempt["max_score"],
            "percentage": round(percentage, 2),
            "passed": attempt["passed"],
            "submitted_at": attempt["submitted_at"],
            "time_taken_minutes": attempt.get("time_taken_minutes"),
            "answers": attempt.get("answers") if quiz.get("show_correct_answers", True) else None
        })
    
    return result


@router.get("/quizzes/{quiz_id}/attempts", response_model=List[dict])
async def list_all_attempts(
    quiz_id: str,
    current_user: dict = Depends(require_instructor),
    db=Depends(get_database)
):
    """List all quiz attempts (instructor/admin only)"""
    quiz_object_id = validate_object_id(quiz_id, "Quiz ID")
    
    quiz = await db.quizzes.find_one({"_id": quiz_object_id})
    if not quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz not found"
        )
    
    # Check permissions
    course = await db.courses.find_one({"_id": quiz["course_id"]})
    if (current_user["role"] != "admin" and 
        str(course["instructor_id"]) != str(current_user["_id"])):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    attempts = await db.quiz_attempts.find({"quiz_id": quiz_object_id}).to_list(length=1000)
    
    result = []
    for attempt in attempts:
        # Get student info
        student = await db.users.find_one({"_id": attempt["student_id"]})
        percentage = (attempt["score"] / attempt["max_score"] * 100) if attempt["max_score"] > 0 else 0
        
        result.append({
            "id": str(attempt["_id"]),
            "student": {
                "id": str(student["_id"]),
                "name": student.get("full_name", ""),
                "email": student.get("email", "")
            } if student else None,
            "score": attempt["score"],
            "max_score": attempt["max_score"],
            "percentage": round(percentage, 2),
            "passed": attempt["passed"],
            "submitted_at": attempt["submitted_at"],
            "time_taken_minutes": attempt.get("time_taken_minutes")
        })
    
    return result


@router.put("/quizzes/{quiz_id}", response_model=QuizResponse)
async def update_quiz(
    quiz_id: str,
    quiz_update: QuizUpdate,
    current_user: dict = Depends(require_instructor),
    db=Depends(get_database)
):
    """Update quiz (instructor/admin only)"""
    quiz_object_id = validate_object_id(quiz_id, "Quiz ID")
    
    quiz = await db.quizzes.find_one({"_id": quiz_object_id})
    if not quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz not found"
        )
    
    # Check permissions
    course = await db.courses.find_one({"_id": quiz["course_id"]})
    if (current_user["role"] != "admin" and 
        str(course["instructor_id"]) != str(current_user["_id"])):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    update_data = quiz_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    update_data["updated_at"] = datetime.utcnow()
    
    await db.quizzes.update_one(
        {"_id": quiz_object_id},
        {"$set": update_data}
    )
    
    updated_quiz = await db.quizzes.find_one({"_id": quiz_object_id})
    
    # Calculate total points
    total_points = sum(q["points"] for q in updated_quiz.get("questions", []))
    updated_quiz["total_points"] = total_points
    
    updated_quiz["_id"] = str(updated_quiz["_id"])
    updated_quiz["course_id"] = str(updated_quiz["course_id"])
    updated_quiz["created_by"] = str(updated_quiz["created_by"])
    
    return updated_quiz


@router.delete("/quizzes/{quiz_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_quiz(
    quiz_id: str,
    current_user: dict = Depends(require_instructor),
    db=Depends(get_database)
):
    """Delete quiz (instructor/admin only)"""
    quiz_object_id = validate_object_id(quiz_id, "Quiz ID")
    
    quiz = await db.quizzes.find_one({"_id": quiz_object_id})
    if not quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz not found"
        )
    
    # Check permissions
    course = await db.courses.find_one({"_id": quiz["course_id"]})
    if (current_user["role"] != "admin" and 
        str(course["instructor_id"]) != str(current_user["_id"])):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Delete attempts
    await db.quiz_attempts.delete_many({"quiz_id": quiz_object_id})
    
    # Delete quiz
    await db.quizzes.delete_one({"_id": quiz_object_id})
    
    return None

