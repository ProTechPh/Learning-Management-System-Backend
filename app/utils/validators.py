from typing import Optional
from bson import ObjectId
from fastapi import HTTPException, status


def validate_object_id(id_str: str, field_name: str = "ID") -> ObjectId:
    """Validate and convert string to ObjectId"""
    if not ObjectId.is_valid(id_str):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid {field_name} format"
        )
    return ObjectId(id_str)


def validate_role(role: str) -> bool:
    """Validate user role"""
    valid_roles = ["student", "instructor", "admin"]
    return role in valid_roles


def validate_course_status(status_str: str) -> bool:
    """Validate course status"""
    valid_statuses = ["draft", "published", "archived"]
    return status_str in valid_statuses


def validate_file_size(file_size: int, max_size: int) -> bool:
    """Validate file size"""
    return file_size <= max_size


def validate_file_type(filename: str, allowed_types: list) -> bool:
    """Validate file type by extension"""
    extension = filename.split(".")[-1].lower()
    return extension in allowed_types

