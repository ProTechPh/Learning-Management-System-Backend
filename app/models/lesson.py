from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from bson import ObjectId


class Attachment(BaseModel):
    file_id: str
    filename: str
    file_type: str
    file_size: int


class LessonBase(BaseModel):
    title: str
    content: str
    order: int = 0
    video_url: Optional[str] = None
    duration_minutes: Optional[int] = None
    is_preview: bool = False  # Can be viewed without enrollment


class LessonCreate(LessonBase):
    course_id: str


class LessonUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    order: Optional[int] = None
    video_url: Optional[str] = None
    duration_minutes: Optional[int] = None
    is_preview: Optional[bool] = None


class LessonResponse(LessonBase):
    id: str = Field(alias="_id")
    course_id: str
    attachments: List[Attachment] = []
    created_at: datetime
    updated_at: datetime
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class LessonInDB(LessonBase):
    id: ObjectId = Field(default_factory=ObjectId, alias="_id")
    course_id: ObjectId
    attachments: List[Attachment] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

