from fastapi import APIRouter, Depends, HTTPException, status
from app.models.assignment import (
    AssignmentCreate, AssignmentResponse, AssignmentUpdate,
    SubmissionCreate, SubmissionGrade
)
from app.database import get_database
from app.dependencies import get_current_active_user, require_instructor
from app.utils.validators import validate_object_id
from bson import ObjectId
from datetime import datetime
from typing import List, Optional

router = APIRouter()


@router.post("/courses/{course_id}/assignments", response_model=AssignmentResponse, status_code=status.HTTP_201_CREATED)
async def create_assignment(
    course_id: str,
    assignment: AssignmentCreate,
    current_user: dict = Depends(require_instructor),
    db=Depends(get_database)
):
    """Create a new assignment (instructor/admin only)"""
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
    
    assignment_dict = assignment.model_dump(exclude={"course_id"})
    assignment_dict["course_id"] = course_object_id
    assignment_dict["created_by"] = current_user["_id"]
    assignment_dict["created_at"] = datetime.utcnow()
    assignment_dict["updated_at"] = datetime.utcnow()
    
    result = await db.assignments.insert_one(assignment_dict)
    created_assignment = await db.assignments.find_one({"_id": result.inserted_id})
    
    # Count submissions
    created_assignment["total_submissions"] = 0
    created_assignment["_id"] = str(created_assignment["_id"])
    created_assignment["course_id"] = str(created_assignment["course_id"])
    created_assignment["created_by"] = str(created_assignment["created_by"])
    
    return created_assignment


@router.get("/courses/{course_id}/assignments", response_model=List[AssignmentResponse])
async def list_assignments(
    course_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """List all assignments in a course"""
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
    
    assignments = await db.assignments.find({"course_id": course_object_id}).to_list(length=1000)
    
    for assignment in assignments:
        # Count submissions
        submission_count = await db.submissions.count_documents({"assignment_id": assignment["_id"]})
        assignment["total_submissions"] = submission_count
        
        assignment["_id"] = str(assignment["_id"])
        assignment["course_id"] = str(assignment["course_id"])
        assignment["created_by"] = str(assignment["created_by"])
    
    return assignments


@router.get("/assignments/{assignment_id}", response_model=dict)
async def get_assignment(
    assignment_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Get assignment details with user's submission if exists"""
    assignment_object_id = validate_object_id(assignment_id, "Assignment ID")
    
    assignment = await db.assignments.find_one({"_id": assignment_object_id})
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found"
        )
    
    # Check enrollment
    if current_user["role"] not in ["instructor", "admin"]:
        enrollment = await db.enrollments.find_one({
            "user_id": current_user["_id"],
            "course_id": assignment["course_id"]
        })
        if not enrollment:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You must be enrolled in this course"
            )
    
    # Get user's submission if exists
    submission = await db.submissions.find_one({
        "assignment_id": assignment_object_id,
        "student_id": current_user["_id"]
    })
    
    assignment["_id"] = str(assignment["_id"])
    assignment["course_id"] = str(assignment["course_id"])
    assignment["created_by"] = str(assignment["created_by"])
    
    result = {
        "assignment": assignment,
        "submission": None
    }
    
    if submission:
        submission["_id"] = str(submission["_id"])
        submission["assignment_id"] = str(submission["assignment_id"])
        submission["student_id"] = str(submission["student_id"])
        if submission.get("graded_by"):
            submission["graded_by"] = str(submission["graded_by"])
        result["submission"] = submission
    
    return result


@router.post("/assignments/{assignment_id}/submit", response_model=dict, status_code=status.HTTP_201_CREATED)
async def submit_assignment(
    assignment_id: str,
    submission: SubmissionCreate,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Submit an assignment"""
    assignment_object_id = validate_object_id(assignment_id, "Assignment ID")
    
    assignment = await db.assignments.find_one({"_id": assignment_object_id})
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found"
        )
    
    # Check enrollment
    enrollment = await db.enrollments.find_one({
        "user_id": current_user["_id"],
        "course_id": assignment["course_id"]
    })
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You must be enrolled in this course"
        )
    
    # Check if already submitted
    existing_submission = await db.submissions.find_one({
        "assignment_id": assignment_object_id,
        "student_id": current_user["_id"]
    })
    
    if existing_submission:
        # Update existing submission
        update_data = submission.model_dump()
        update_data["submitted_at"] = datetime.utcnow()
        
        await db.submissions.update_one(
            {"_id": existing_submission["_id"]},
            {"$set": update_data}
        )
        
        updated_submission = await db.submissions.find_one({"_id": existing_submission["_id"]})
        updated_submission["_id"] = str(updated_submission["_id"])
        updated_submission["assignment_id"] = str(updated_submission["assignment_id"])
        updated_submission["student_id"] = str(updated_submission["student_id"])
        
        return {"message": "Submission updated", "submission": updated_submission}
    
    # Create new submission
    submission_dict = submission.model_dump()
    submission_dict["assignment_id"] = assignment_object_id
    submission_dict["student_id"] = current_user["_id"]
    submission_dict["submitted_at"] = datetime.utcnow()
    submission_dict["max_score"] = assignment.get("max_score", 100.0)
    submission_dict["score"] = None
    submission_dict["feedback"] = None
    submission_dict["graded_at"] = None
    submission_dict["graded_by"] = None
    
    result = await db.submissions.insert_one(submission_dict)
    created_submission = await db.submissions.find_one({"_id": result.inserted_id})
    
    created_submission["_id"] = str(created_submission["_id"])
    created_submission["assignment_id"] = str(created_submission["assignment_id"])
    created_submission["student_id"] = str(created_submission["student_id"])
    
    return {"message": "Submission created", "submission": created_submission}


@router.put("/assignments/{assignment_id}/submissions/{submission_id}/grade", response_model=dict)
async def grade_submission(
    assignment_id: str,
    submission_id: str,
    grade: SubmissionGrade,
    current_user: dict = Depends(require_instructor),
    db=Depends(get_database)
):
    """Grade an assignment submission (instructor/admin only)"""
    assignment_object_id = validate_object_id(assignment_id, "Assignment ID")
    submission_object_id = validate_object_id(submission_id, "Submission ID")
    
    assignment = await db.assignments.find_one({"_id": assignment_object_id})
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found"
        )
    
    # Check permissions
    course = await db.courses.find_one({"_id": assignment["course_id"]})
    if (current_user["role"] != "admin" and 
        str(course["instructor_id"]) != str(current_user["_id"])):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    submission = await db.submissions.find_one({"_id": submission_object_id})
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )
    
    # Validate score
    if grade.score > assignment.get("max_score", 100.0):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Score cannot exceed maximum score of {assignment.get('max_score', 100.0)}"
        )
    
    # Update submission with grade
    await db.submissions.update_one(
        {"_id": submission_object_id},
        {
            "$set": {
                "score": grade.score,
                "feedback": grade.feedback,
                "graded_at": datetime.utcnow(),
                "graded_by": current_user["_id"]
            }
        }
    )
    
    graded_submission = await db.submissions.find_one({"_id": submission_object_id})
    graded_submission["_id"] = str(graded_submission["_id"])
    graded_submission["assignment_id"] = str(graded_submission["assignment_id"])
    graded_submission["student_id"] = str(graded_submission["student_id"])
    graded_submission["graded_by"] = str(graded_submission["graded_by"])
    
    return {"message": "Submission graded", "submission": graded_submission}


@router.get("/assignments/{assignment_id}/submissions", response_model=List[dict])
async def list_submissions(
    assignment_id: str,
    current_user: dict = Depends(require_instructor),
    db=Depends(get_database)
):
    """List all submissions for an assignment (instructor/admin only)"""
    assignment_object_id = validate_object_id(assignment_id, "Assignment ID")
    
    assignment = await db.assignments.find_one({"_id": assignment_object_id})
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found"
        )
    
    # Check permissions
    course = await db.courses.find_one({"_id": assignment["course_id"]})
    if (current_user["role"] != "admin" and 
        str(course["instructor_id"]) != str(current_user["_id"])):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    submissions = await db.submissions.find({"assignment_id": assignment_object_id}).to_list(length=1000)
    
    result = []
    for submission in submissions:
        # Get student info
        student = await db.users.find_one({"_id": submission["student_id"]})
        
        result.append({
            "id": str(submission["_id"]),
            "student": {
                "id": str(student["_id"]),
                "name": student.get("full_name", ""),
                "email": student.get("email", "")
            } if student else None,
            "submitted_at": submission.get("submitted_at"),
            "score": submission.get("score"),
            "max_score": submission.get("max_score"),
            "graded_at": submission.get("graded_at"),
            "submission_text": submission.get("submission_text"),
            "attachment_ids": submission.get("attachment_ids", [])
        })
    
    return result


@router.put("/assignments/{assignment_id}", response_model=AssignmentResponse)
async def update_assignment(
    assignment_id: str,
    assignment_update: AssignmentUpdate,
    current_user: dict = Depends(require_instructor),
    db=Depends(get_database)
):
    """Update assignment (instructor/admin only)"""
    assignment_object_id = validate_object_id(assignment_id, "Assignment ID")
    
    assignment = await db.assignments.find_one({"_id": assignment_object_id})
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found"
        )
    
    # Check permissions
    course = await db.courses.find_one({"_id": assignment["course_id"]})
    if (current_user["role"] != "admin" and 
        str(course["instructor_id"]) != str(current_user["_id"])):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    update_data = assignment_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    update_data["updated_at"] = datetime.utcnow()
    
    await db.assignments.update_one(
        {"_id": assignment_object_id},
        {"$set": update_data}
    )
    
    updated_assignment = await db.assignments.find_one({"_id": assignment_object_id})
    
    # Count submissions
    submission_count = await db.submissions.count_documents({"assignment_id": assignment_object_id})
    updated_assignment["total_submissions"] = submission_count
    
    updated_assignment["_id"] = str(updated_assignment["_id"])
    updated_assignment["course_id"] = str(updated_assignment["course_id"])
    updated_assignment["created_by"] = str(updated_assignment["created_by"])
    
    return updated_assignment


@router.delete("/assignments/{assignment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_assignment(
    assignment_id: str,
    current_user: dict = Depends(require_instructor),
    db=Depends(get_database)
):
    """Delete assignment (instructor/admin only)"""
    assignment_object_id = validate_object_id(assignment_id, "Assignment ID")
    
    assignment = await db.assignments.find_one({"_id": assignment_object_id})
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found"
        )
    
    # Check permissions
    course = await db.courses.find_one({"_id": assignment["course_id"]})
    if (current_user["role"] != "admin" and 
        str(course["instructor_id"]) != str(current_user["_id"])):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Delete submissions
    await db.submissions.delete_many({"assignment_id": assignment_object_id})
    
    # Delete assignment
    await db.assignments.delete_one({"_id": assignment_object_id})
    
    return None

