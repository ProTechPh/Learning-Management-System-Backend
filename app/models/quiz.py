from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId


class QuizQuestion(BaseModel):
    question_id: str = Field(default_factory=lambda: str(ObjectId()))
    question_text: str
    question_type: str  # multiple_choice, true_false, short_answer, essay
    options: List[str] = []  # For multiple choice
    correct_answer: Optional[str] = None  # For auto-graded questions
    points: float = 1.0
    explanation: Optional[str] = None


class QuizAnswer(BaseModel):
    question_id: str
    answer: str


class QuizBase(BaseModel):
    title: str
    description: Optional[str] = None
    instructions: Optional[str] = None
    time_limit_minutes: Optional[int] = None
    passing_score: float = 70.0
    max_attempts: int = 1
    show_correct_answers: bool = True  # After submission
    randomize_questions: bool = False


class QuizCreate(QuizBase):
    course_id: str
    questions: List[QuizQuestion]


class QuizUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    instructions: Optional[str] = None
    time_limit_minutes: Optional[int] = None
    passing_score: Optional[float] = None
    max_attempts: Optional[int] = None
    show_correct_answers: Optional[bool] = None
    randomize_questions: Optional[bool] = None
    questions: Optional[List[QuizQuestion]] = None


class QuizAttemptCreate(BaseModel):
    answers: List[QuizAnswer]


class QuizResponse(QuizBase):
    id: str = Field(alias="_id")
    course_id: str
    created_by: str
    questions: List[QuizQuestion]
    total_points: float
    created_at: datetime
    updated_at: datetime
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class QuizResponseStudent(QuizBase):
    """Quiz response without answers (for students)"""
    id: str = Field(alias="_id")
    course_id: str
    total_points: float
    question_count: int
    created_at: datetime
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class QuizInDB(QuizBase):
    id: ObjectId = Field(default_factory=ObjectId, alias="_id")
    course_id: ObjectId
    created_by: ObjectId
    questions: List[QuizQuestion]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class QuizAttemptInDB(BaseModel):
    id: ObjectId = Field(default_factory=ObjectId, alias="_id")
    quiz_id: ObjectId
    student_id: ObjectId
    answers: List[QuizAnswer]
    score: float
    max_score: float
    passed: bool
    started_at: datetime = Field(default_factory=datetime.utcnow)
    submitted_at: Optional[datetime] = None
    time_taken_minutes: Optional[int] = None
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class QuizAttemptResponse(BaseModel):
    id: str = Field(alias="_id")
    quiz_id: str
    student_id: str
    score: float
    max_score: float
    percentage: float
    passed: bool
    submitted_at: datetime
    time_taken_minutes: Optional[int] = None
    answers: Optional[List[QuizAnswer]] = None
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

