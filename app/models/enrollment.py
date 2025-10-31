from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from bson import ObjectId


class LessonProgress(BaseModel):
    lesson_id: str
    completed: bool = False
    completed_at: Optional[datetime] = None


class EnrollmentBase(BaseModel):
    status: str = "active"  # active, completed, dropped


class EnrollmentCreate(BaseModel):
    course_id: str


class EnrollmentResponse(EnrollmentBase):
    id: str = Field(alias="_id")
    user_id: str
    course_id: str
    enrolled_at: datetime
    progress_percentage: float = 0.0
    completed_lessons: List[str] = []
    last_accessed: Optional[datetime] = None
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class EnrollmentInDB(EnrollmentBase):
    id: ObjectId = Field(default_factory=ObjectId, alias="_id")
    user_id: ObjectId
    course_id: ObjectId
    enrolled_at: datetime = Field(default_factory=datetime.utcnow)
    progress_percentage: float = 0.0
    completed_lessons: List[ObjectId] = []
    last_accessed: Optional[datetime] = None
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

