from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from bson import ObjectId


class AssignmentSubmission(BaseModel):
    student_id: str
    submitted_at: datetime
    submission_text: Optional[str] = None
    attachment_ids: List[str] = []
    score: Optional[float] = None
    max_score: float
    feedback: Optional[str] = None
    graded_at: Optional[datetime] = None
    graded_by: Optional[str] = None


class AssignmentBase(BaseModel):
    title: str
    description: str
    max_score: float = 100.0
    due_date: Optional[datetime] = None
    allow_late_submission: bool = True
    instructions: Optional[str] = None


class AssignmentCreate(AssignmentBase):
    course_id: str


class AssignmentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    max_score: Optional[float] = None
    due_date: Optional[datetime] = None
    allow_late_submission: Optional[bool] = None
    instructions: Optional[str] = None


class SubmissionCreate(BaseModel):
    submission_text: Optional[str] = None
    attachment_ids: List[str] = []


class SubmissionGrade(BaseModel):
    score: float
    feedback: Optional[str] = None


class AssignmentResponse(AssignmentBase):
    id: str = Field(alias="_id")
    course_id: str
    created_by: str
    created_at: datetime
    updated_at: datetime
    total_submissions: int = 0
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class AssignmentInDB(AssignmentBase):
    id: ObjectId = Field(default_factory=ObjectId, alias="_id")
    course_id: ObjectId
    created_by: ObjectId
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class SubmissionInDB(BaseModel):
    id: ObjectId = Field(default_factory=ObjectId, alias="_id")
    assignment_id: ObjectId
    student_id: ObjectId
    submitted_at: datetime = Field(default_factory=datetime.utcnow)
    submission_text: Optional[str] = None
    attachment_ids: List[str] = []
    score: Optional[float] = None
    max_score: float
    feedback: Optional[str] = None
    graded_at: Optional[datetime] = None
    graded_by: Optional[ObjectId] = None
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

