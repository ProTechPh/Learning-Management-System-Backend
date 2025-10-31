from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from bson import ObjectId


class CourseBase(BaseModel):
    title: str
    description: str
    syllabus: Optional[str] = None
    category: Optional[str] = None
    level: str = "beginner"  # beginner, intermediate, advanced
    thumbnail_url: Optional[str] = None
    status: str = "draft"  # draft, published, archived


class CourseCreate(CourseBase):
    pass


class CourseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    syllabus: Optional[str] = None
    category: Optional[str] = None
    level: Optional[str] = None
    thumbnail_url: Optional[str] = None
    status: Optional[str] = None


class CourseResponse(CourseBase):
    id: str = Field(alias="_id")
    instructor_id: str
    instructor_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    total_lessons: int = 0
    total_enrollments: int = 0
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class CourseInDB(CourseBase):
    id: ObjectId = Field(default_factory=ObjectId, alias="_id")
    instructor_id: ObjectId
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

