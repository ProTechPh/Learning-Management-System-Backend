from app.models.quiz import QuizQuestion, QuizAnswer
from typing import List, Dict
import re


def grade_quiz(questions: List[QuizQuestion], answers: List[QuizAnswer]) -> Dict:
    """
    Grade quiz answers and return results
    Returns: {
        "score": float,
        "max_score": float,
        "results": List[dict]
    }
    """
    total_score = 0.0
    max_score = 0.0
    results = []
    
    # Create answer map for easy lookup
    answer_map = {answer.question_id: answer.answer for answer in answers}
    
    for question in questions:
        max_score += question.points
        question_result = {
            "question_id": question.question_id,
            "question_text": question.question_text,
            "question_type": question.question_type,
            "points": question.points,
            "earned_points": 0.0,
            "correct": False,
            "user_answer": None,
            "correct_answer": question.correct_answer,
            "explanation": question.explanation
        }
        
        user_answer = answer_map.get(question.question_id)
        question_result["user_answer"] = user_answer
        
        if user_answer is None:
            results.append(question_result)
            continue
        
        # Grade based on question type
        if question.question_type in ["multiple_choice", "true_false"]:
            if question.correct_answer and user_answer.strip().lower() == question.correct_answer.strip().lower():
                question_result["correct"] = True
                question_result["earned_points"] = question.points
                total_score += question.points
        
        elif question.question_type == "short_answer":
            # Case-insensitive comparison, strip whitespace
            if question.correct_answer:
                user_normalized = user_answer.strip().lower()
                correct_normalized = question.correct_answer.strip().lower()
                
                if user_normalized == correct_normalized:
                    question_result["correct"] = True
                    question_result["earned_points"] = question.points
                    total_score += question.points
        
        # Essay questions require manual grading
        elif question.question_type == "essay":
            question_result["requires_manual_grading"] = True
        
        results.append(question_result)
    
    return {
        "score": total_score,
        "max_score": max_score,
        "percentage": (total_score / max_score * 100) if max_score > 0 else 0,
        "results": results
    }


def calculate_passing_status(score: float, max_score: float, passing_score: float) -> bool:
    """Calculate if a quiz attempt passed"""
    if max_score == 0:
        return False
    
    percentage = (score / max_score) * 100
    return percentage >= passing_score

