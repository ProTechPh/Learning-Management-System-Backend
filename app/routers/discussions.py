from fastapi import APIRouter, Depends, HTTPException, status
from app.models.discussion import (
    DiscussionCreate, DiscussionResponse, DiscussionUpdate,
    ReplyCreate, VoteAction
)
from app.database import get_database
from app.dependencies import get_current_active_user
from app.utils.validators import validate_object_id
from bson import ObjectId
from datetime import datetime
from typing import List

router = APIRouter()


@router.post("/courses/{course_id}/discussions", response_model=DiscussionResponse, status_code=status.HTTP_201_CREATED)
async def create_discussion(
    course_id: str,
    discussion: DiscussionCreate,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Create a new discussion thread"""
    course_object_id = validate_object_id(course_id, "Course ID")
    
    # Check if course exists
    course = await db.courses.find_one({"_id": course_object_id})
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    # Check enrollment (or instructor/admin)
    if current_user["role"] not in ["instructor", "admin"]:
        enrollment = await db.enrollments.find_one({
            "user_id": current_user["_id"],
            "course_id": course_object_id
        })
        if not enrollment:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You must be enrolled in this course"
            )
    
    discussion_dict = discussion.model_dump(exclude={"course_id"})
    discussion_dict["course_id"] = course_object_id
    discussion_dict["user_id"] = current_user["_id"]
    discussion_dict["user_name"] = current_user.get("full_name", "")
    discussion_dict["replies"] = []
    discussion_dict["votes"] = 0
    discussion_dict["voted_by"] = []
    discussion_dict["is_pinned"] = False
    discussion_dict["created_at"] = datetime.utcnow()
    discussion_dict["updated_at"] = datetime.utcnow()
    
    result = await db.discussions.insert_one(discussion_dict)
    created_discussion = await db.discussions.find_one({"_id": result.inserted_id})
    
    created_discussion["_id"] = str(created_discussion["_id"])
    created_discussion["course_id"] = str(created_discussion["course_id"])
    created_discussion["user_id"] = str(created_discussion["user_id"])
    created_discussion["reply_count"] = 0
    
    return created_discussion


@router.get("/courses/{course_id}/discussions", response_model=List[DiscussionResponse])
async def list_discussions(
    course_id: str,
    skip: int = 0,
    limit: int = 20,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """List all discussions in a course"""
    course_object_id = validate_object_id(course_id, "Course ID")
    
    # Check access
    if current_user["role"] not in ["instructor", "admin"]:
        enrollment = await db.enrollments.find_one({
            "user_id": current_user["_id"],
            "course_id": course_object_id
        })
        if not enrollment:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You must be enrolled in this course"
            )
    
    discussions = await db.discussions.find(
        {"course_id": course_object_id}
    ).sort([("is_pinned", -1), ("created_at", -1)]).skip(skip).limit(limit).to_list(length=limit)
    
    result = []
    for discussion in discussions:
        discussion["_id"] = str(discussion["_id"])
        discussion["course_id"] = str(discussion["course_id"])
        discussion["user_id"] = str(discussion["user_id"])
        discussion["reply_count"] = len(discussion.get("replies", []))
        result.append(discussion)
    
    return result


@router.get("/discussions/{discussion_id}", response_model=DiscussionResponse)
async def get_discussion(
    discussion_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Get discussion with all replies"""
    discussion_object_id = validate_object_id(discussion_id, "Discussion ID")
    
    discussion = await db.discussions.find_one({"_id": discussion_object_id})
    if not discussion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Discussion not found"
        )
    
    # Check access
    if current_user["role"] not in ["instructor", "admin"]:
        enrollment = await db.enrollments.find_one({
            "user_id": current_user["_id"],
            "course_id": discussion["course_id"]
        })
        if not enrollment:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You must be enrolled in this course"
            )
    
    discussion["_id"] = str(discussion["_id"])
    discussion["course_id"] = str(discussion["course_id"])
    discussion["user_id"] = str(discussion["user_id"])
    discussion["reply_count"] = len(discussion.get("replies", []))
    
    return discussion


@router.post("/discussions/{discussion_id}/reply", response_model=DiscussionResponse)
async def reply_to_discussion(
    discussion_id: str,
    reply: ReplyCreate,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Reply to a discussion"""
    discussion_object_id = validate_object_id(discussion_id, "Discussion ID")
    
    discussion = await db.discussions.find_one({"_id": discussion_object_id})
    if not discussion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Discussion not found"
        )
    
    # Check enrollment
    if current_user["role"] not in ["instructor", "admin"]:
        enrollment = await db.enrollments.find_one({
            "user_id": current_user["_id"],
            "course_id": discussion["course_id"]
        })
        if not enrollment:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You must be enrolled in this course"
            )
    
    # Create reply
    reply_dict = {
        "reply_id": str(ObjectId()),
        "user_id": str(current_user["_id"]),
        "user_name": current_user.get("full_name", ""),
        "content": reply.content,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "votes": 0
    }
    
    await db.discussions.update_one(
        {"_id": discussion_object_id},
        {
            "$push": {"replies": reply_dict},
            "$set": {"updated_at": datetime.utcnow()}
        }
    )
    
    updated_discussion = await db.discussions.find_one({"_id": discussion_object_id})
    updated_discussion["_id"] = str(updated_discussion["_id"])
    updated_discussion["course_id"] = str(updated_discussion["course_id"])
    updated_discussion["user_id"] = str(updated_discussion["user_id"])
    updated_discussion["reply_count"] = len(updated_discussion.get("replies", []))
    
    return updated_discussion


@router.post("/discussions/{discussion_id}/vote", response_model=dict)
async def vote_discussion(
    discussion_id: str,
    vote: VoteAction,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Vote on a discussion (upvote/downvote/remove)"""
    discussion_object_id = validate_object_id(discussion_id, "Discussion ID")
    
    discussion = await db.discussions.find_one({"_id": discussion_object_id})
    if not discussion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Discussion not found"
        )
    
    # Check enrollment
    if current_user["role"] not in ["instructor", "admin"]:
        enrollment = await db.enrollments.find_one({
            "user_id": current_user["_id"],
            "course_id": discussion["course_id"]
        })
        if not enrollment:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You must be enrolled in this course"
            )
    
    voted_by = discussion.get("voted_by", [])
    current_votes = discussion.get("votes", 0)
    user_voted = current_user["_id"] in voted_by
    
    if vote.action == "upvote":
        if not user_voted:
            await db.discussions.update_one(
                {"_id": discussion_object_id},
                {
                    "$inc": {"votes": 1},
                    "$addToSet": {"voted_by": current_user["_id"]}
                }
            )
            return {"message": "Upvoted", "votes": current_votes + 1}
        else:
            return {"message": "Already voted", "votes": current_votes}
    
    elif vote.action == "downvote":
        if not user_voted:
            await db.discussions.update_one(
                {"_id": discussion_object_id},
                {
                    "$inc": {"votes": -1},
                    "$addToSet": {"voted_by": current_user["_id"]}
                }
            )
            return {"message": "Downvoted", "votes": current_votes - 1}
        else:
            return {"message": "Already voted", "votes": current_votes}
    
    elif vote.action == "remove":
        if user_voted:
            # Can't determine if it was upvote or downvote, so just remove from voted_by
            await db.discussions.update_one(
                {"_id": discussion_object_id},
                {"$pull": {"voted_by": current_user["_id"]}}
            )
            return {"message": "Vote removed", "votes": current_votes}
        else:
            return {"message": "No vote to remove", "votes": current_votes}
    
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Invalid vote action"
    )


@router.put("/discussions/{discussion_id}", response_model=DiscussionResponse)
async def update_discussion(
    discussion_id: str,
    discussion_update: DiscussionUpdate,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Update discussion (author, instructor, or admin only)"""
    discussion_object_id = validate_object_id(discussion_id, "Discussion ID")
    
    discussion = await db.discussions.find_one({"_id": discussion_object_id})
    if not discussion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Discussion not found"
        )
    
    # Check permissions
    course = await db.courses.find_one({"_id": discussion["course_id"]})
    is_author = str(discussion["user_id"]) == str(current_user["_id"])
    is_instructor = str(course.get("instructor_id")) == str(current_user["_id"])
    is_admin = current_user["role"] == "admin"
    
    if not (is_author or is_instructor or is_admin):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    update_data = discussion_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    update_data["updated_at"] = datetime.utcnow()
    
    await db.discussions.update_one(
        {"_id": discussion_object_id},
        {"$set": update_data}
    )
    
    updated_discussion = await db.discussions.find_one({"_id": discussion_object_id})
    updated_discussion["_id"] = str(updated_discussion["_id"])
    updated_discussion["course_id"] = str(updated_discussion["course_id"])
    updated_discussion["user_id"] = str(updated_discussion["user_id"])
    updated_discussion["reply_count"] = len(updated_discussion.get("replies", []))
    
    return updated_discussion


@router.delete("/discussions/{discussion_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_discussion(
    discussion_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Delete discussion (author, instructor, or admin only)"""
    discussion_object_id = validate_object_id(discussion_id, "Discussion ID")
    
    discussion = await db.discussions.find_one({"_id": discussion_object_id})
    if not discussion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Discussion not found"
        )
    
    # Check permissions
    course = await db.courses.find_one({"_id": discussion["course_id"]})
    is_author = str(discussion["user_id"]) == str(current_user["_id"])
    is_instructor = str(course.get("instructor_id")) == str(current_user["_id"])
    is_admin = current_user["role"] == "admin"
    
    if not (is_author or is_instructor or is_admin):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    await db.discussions.delete_one({"_id": discussion_object_id})
    
    return None

