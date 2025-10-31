from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId


class FileUploadResponse(BaseModel):
    file_id: str
    filename: str
    file_type: str
    file_size: int
    upload_url: str


class FileInDB(BaseModel):
    id: ObjectId = Field(default_factory=ObjectId, alias="_id")
    filename: str
    original_filename: str
    file_type: str
    file_size: int
    file_path: str
    uploaded_by: ObjectId
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    related_to: Optional[str] = None  # assignment, lesson, etc.
    related_id: Optional[ObjectId] = None
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

