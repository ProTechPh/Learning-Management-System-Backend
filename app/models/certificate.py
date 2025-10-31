from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId
import secrets


class CertificateBase(BaseModel):
    certificate_id: str = Field(default_factory=lambda: secrets.token_urlsafe(16))
    completion_score: Optional[float] = None


class CertificateResponse(CertificateBase):
    id: str = Field(alias="_id")
    user_id: str
    user_name: str
    course_id: str
    course_title: str
    issued_at: datetime
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class CertificateInDB(CertificateBase):
    id: ObjectId = Field(default_factory=ObjectId, alias="_id")
    user_id: ObjectId
    user_name: str
    course_id: ObjectId
    course_title: str
    instructor_name: str
    issued_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class CertificateVerification(BaseModel):
    valid: bool
    certificate: Optional[CertificateResponse] = None
    message: str

