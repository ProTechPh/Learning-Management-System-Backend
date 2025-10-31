from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from bson import ObjectId


class DiscussionReply(BaseModel):
    reply_id: str = Field(default_factory=lambda: str(ObjectId()))
    user_id: str
    user_name: str
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    votes: int = 0


class DiscussionBase(BaseModel):
    title: str
    content: str


class DiscussionCreate(DiscussionBase):
    course_id: str


class DiscussionUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None


class ReplyCreate(BaseModel):
    content: str


class VoteAction(BaseModel):
    action: str  # upvote, downvote, remove


class DiscussionResponse(DiscussionBase):
    id: str = Field(alias="_id")
    course_id: str
    user_id: str
    user_name: str
    replies: List[DiscussionReply] = []
    votes: int = 0
    reply_count: int = 0
    is_pinned: bool = False
    created_at: datetime
    updated_at: datetime
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class DiscussionInDB(DiscussionBase):
    id: ObjectId = Field(default_factory=ObjectId, alias="_id")
    course_id: ObjectId
    user_id: ObjectId
    user_name: str
    replies: List[Dict] = []
    votes: int = 0
    voted_by: List[ObjectId] = []  # Track who voted
    is_pinned: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

