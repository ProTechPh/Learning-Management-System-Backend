from fastapi import APIRouter, Depends, HTTPException, status
from app.models.user import UserCreate, UserResponse, UserUpdate, Token, LoginRequest
from app.database import get_database
from app.dependencies import get_current_active_user, require_admin
from app.utils.auth import get_password_hash, verify_password, create_access_token
from app.utils.validators import validate_object_id, validate_role
from bson import ObjectId
from datetime import datetime
from typing import List, Optional

router = APIRouter()


def enrich_user_response(user: dict) -> dict:
    """Add compatibility fields to user response"""
    user_response = {**user}
    user_response["id"] = str(user_response["_id"])
    user_response["_id"] = str(user_response["_id"])
    user_response["user_id"] = str(user["_id"])  # Add user_id for compatibility
    user_response["username"] = user_response.get("full_name")
    
    # Split full_name into first_name and last_name for compatibility
    full_name = user_response.get("full_name", "")
    name_parts = full_name.split(" ", 1)
    user_response["first_name"] = name_parts[0] if name_parts else ""
    user_response["last_name"] = name_parts[1] if len(name_parts) > 1 else ""
    
    return user_response


@router.post("/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(user: UserCreate, db=Depends(get_database)):
    """Register a new user"""
    # Check if user already exists
    existing_user = await db.users.find_one({"email": user.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Validate role
    if not validate_role(user.role):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid role"
        )
    
    # Create user document
    user_dict = user.model_dump(exclude={"password"})
    user_dict["hashed_password"] = get_password_hash(user.password)
    user_dict["created_at"] = datetime.utcnow()
    user_dict["updated_at"] = datetime.utcnow()
    user_dict["is_active"] = True
    
    result = await db.users.insert_one(user_dict)
    created_user = await db.users.find_one({"_id": result.inserted_id})
    
    return enrich_user_response(created_user)


@router.post("/auth/login", response_model=Token)
async def login(login_data: LoginRequest, db=Depends(get_database)):
    """Login user and return JWT token"""
    # Find user
    user = await db.users.find_one({"email": login_data.email})
    if not user or not verify_password(login_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    # Create access token
    access_token = create_access_token(data={"sub": str(user["_id"])})
    
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/users/me", response_model=UserResponse)
async def get_current_user_profile(current_user: dict = Depends(get_current_active_user)):
    """Get current user profile"""
    return enrich_user_response(current_user)


@router.put("/users/me", response_model=UserResponse)
async def update_current_user(
    user_update: UserUpdate,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Update current user profile"""
    update_data = user_update.model_dump(exclude_unset=True)
    
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    # Handle first_name/last_name updates - combine them into full_name
    if "first_name" in update_data or "last_name" in update_data:
        first = update_data.pop("first_name", None)
        last = update_data.pop("last_name", None)
        
        # Get current values if not provided
        if first is None:
            current_full = current_user.get("full_name", "")
            first = current_full.split(" ", 1)[0] if current_full else ""
        if last is None:
            current_full = current_user.get("full_name", "")
            parts = current_full.split(" ", 1)
            last = parts[1] if len(parts) > 1 else ""
        
        # Combine into full_name
        update_data["full_name"] = f"{first} {last}".strip()
    
    update_data["updated_at"] = datetime.utcnow()
    
    await db.users.update_one(
        {"_id": current_user["_id"]},
        {"$set": update_data}
    )
    
    updated_user = await db.users.find_one({"_id": current_user["_id"]})
    
    return enrich_user_response(updated_user)


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Get user by ID (admin/instructor only or self)"""
    user_object_id = validate_object_id(user_id, "User ID")
    
    # Check permissions
    if (current_user["role"] not in ["admin", "instructor"] and 
        str(current_user["_id"]) != user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    user = await db.users.find_one({"_id": user_object_id})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return enrich_user_response(user)


@router.get("/users", response_model=List[UserResponse])
async def list_users(
    skip: int = 0,
    limit: int = 10,
    role: Optional[str] = None,
    current_user: dict = Depends(require_admin),
    db=Depends(get_database)
):
    """List all users (admin only)"""
    query = {}
    if role:
        query["role"] = role
    
    users = await db.users.find(query).skip(skip).limit(limit).to_list(length=limit)
    
    return [enrich_user_response(user) for user in users]


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    current_user: dict = Depends(require_admin),
    db=Depends(get_database)
):
    """Delete user (admin only)"""
    user_object_id = validate_object_id(user_id, "User ID")
    
    result = await db.users.delete_one({"_id": user_object_id})
    
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return None

