from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from app.models.certificate import CertificateResponse, CertificateVerification
from app.database import get_database
from app.dependencies import get_current_active_user
from app.utils.validators import validate_object_id
from app.services.certificate_service import generate_certificate_pdf
from bson import ObjectId
from datetime import datetime
import os

router = APIRouter()


async def check_course_completion(user_id: ObjectId, course_id: ObjectId, db) -> tuple[bool, float]:
    """
    Check if user has completed the course
    Returns: (completed, avg_score)
    """
    enrollment = await db.enrollments.find_one({
        "user_id": user_id,
        "course_id": course_id
    })
    
    if not enrollment:
        return False, 0.0
    
    # Check if all lessons are completed (100% progress)
    if enrollment.get("progress_percentage", 0) < 100:
        return False, 0.0
    
    # Calculate average score from assignments and quizzes
    total_score = 0.0
    total_items = 0
    
    # Get assignment scores
    assignments = await db.assignments.find({"course_id": course_id}).to_list(length=1000)
    for assignment in assignments:
        submission = await db.submissions.find_one({
            "assignment_id": assignment["_id"],
            "student_id": user_id,
            "score": {"$ne": None}
        })
        if submission:
            percentage = (submission["score"] / submission["max_score"] * 100) if submission["max_score"] > 0 else 0
            total_score += percentage
            total_items += 1
    
    # Get quiz scores
    quizzes = await db.quizzes.find({"course_id": course_id}).to_list(length=1000)
    for quiz in quizzes:
        # Get best attempt
        attempts = await db.quiz_attempts.find({
            "quiz_id": quiz["_id"],
            "student_id": user_id
        }).sort("score", -1).limit(1).to_list(length=1)
        
        if attempts:
            best_attempt = attempts[0]
            percentage = (best_attempt["score"] / best_attempt["max_score"] * 100) if best_attempt["max_score"] > 0 else 0
            total_score += percentage
            total_items += 1
    
    avg_score = (total_score / total_items) if total_items > 0 else 100.0
    
    return True, avg_score


@router.get("/courses/{course_id}/certificate", response_model=CertificateResponse)
async def get_or_generate_certificate(
    course_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Get or generate certificate for course completion"""
    course_object_id = validate_object_id(course_id, "Course ID")
    
    # Check if course exists
    course = await db.courses.find_one({"_id": course_object_id})
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    # Check if certificate already exists
    existing_cert = await db.certificates.find_one({
        "user_id": current_user["_id"],
        "course_id": course_object_id
    })
    
    if existing_cert:
        existing_cert["_id"] = str(existing_cert["_id"])
        existing_cert["user_id"] = str(existing_cert["user_id"])
        existing_cert["course_id"] = str(existing_cert["course_id"])
        return existing_cert
    
    # Check if user has completed the course
    completed, avg_score = await check_course_completion(
        current_user["_id"],
        course_object_id,
        db
    )
    
    if not completed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Course not completed yet. Please complete all lessons."
        )
    
    # Get instructor info
    instructor = await db.users.find_one({"_id": course["instructor_id"]})
    
    # Generate certificate
    import secrets
    certificate_dict = {
        "user_id": current_user["_id"],
        "user_name": current_user.get("full_name", ""),
        "course_id": course_object_id,
        "course_title": course.get("title", ""),
        "instructor_name": instructor.get("full_name", "") if instructor else "",
        "certificate_id": secrets.token_urlsafe(16),
        "completion_score": round(avg_score, 2),
        "issued_at": datetime.utcnow()
    }
    
    result = await db.certificates.insert_one(certificate_dict)
    created_cert = await db.certificates.find_one({"_id": result.inserted_id})
    
    created_cert["_id"] = str(created_cert["_id"])
    created_cert["user_id"] = str(created_cert["user_id"])
    created_cert["course_id"] = str(created_cert["course_id"])
    
    return created_cert


@router.get("/certificates/{certificate_id}", response_model=CertificateResponse)
async def get_certificate(
    certificate_id: str,
    db=Depends(get_database)
):
    """Get certificate by ID"""
    # Try as ObjectId first
    try:
        cert_object_id = ObjectId(certificate_id)
        certificate = await db.certificates.find_one({"_id": cert_object_id})
    except:
        # Try as certificate_id (the unique string)
        certificate = await db.certificates.find_one({"certificate_id": certificate_id})
    
    if not certificate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Certificate not found"
        )
    
    certificate["_id"] = str(certificate["_id"])
    certificate["user_id"] = str(certificate["user_id"])
    certificate["course_id"] = str(certificate["course_id"])
    
    return certificate


@router.get("/certificates/{certificate_id}/download")
async def download_certificate(
    certificate_id: str,
    db=Depends(get_database)
):
    """Download certificate as PDF"""
    # Try as ObjectId first
    try:
        cert_object_id = ObjectId(certificate_id)
        certificate = await db.certificates.find_one({"_id": cert_object_id})
    except:
        # Try as certificate_id (the unique string)
        certificate = await db.certificates.find_one({"certificate_id": certificate_id})
    
    if not certificate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Certificate not found"
        )
    
    # Generate PDF
    pdf_dir = "uploads/certificates"
    os.makedirs(pdf_dir, exist_ok=True)
    pdf_path = os.path.join(pdf_dir, f"{certificate['certificate_id']}.pdf")
    
    # Generate PDF if it doesn't exist
    if not os.path.exists(pdf_path):
        generate_certificate_pdf({
            "user_name": certificate["user_name"],
            "course_title": certificate["course_title"],
            "instructor_name": certificate["instructor_name"],
            "issued_at": certificate["issued_at"],
            "certificate_id": certificate["certificate_id"],
            "completion_score": certificate.get("completion_score")
        }, pdf_path)
    
    return FileResponse(
        path=pdf_path,
        filename=f"certificate_{certificate['certificate_id']}.pdf",
        media_type="application/pdf"
    )


@router.get("/certificates/verify/{certificate_id}", response_model=CertificateVerification)
async def verify_certificate(
    certificate_id: str,
    db=Depends(get_database)
):
    """Verify certificate authenticity"""
    # Search by certificate_id (the unique string)
    certificate = await db.certificates.find_one({"certificate_id": certificate_id})
    
    if not certificate:
        return {
            "valid": False,
            "certificate": None,
            "message": "Certificate not found or invalid"
        }
    
    certificate["_id"] = str(certificate["_id"])
    certificate["user_id"] = str(certificate["user_id"])
    certificate["course_id"] = str(certificate["course_id"])
    
    return {
        "valid": True,
        "certificate": certificate,
        "message": "Certificate is valid"
    }

