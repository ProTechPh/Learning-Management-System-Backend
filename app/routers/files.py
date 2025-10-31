from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.responses import FileResponse
from app.models.file import FileUploadResponse
from app.database import get_database
from app.dependencies import get_current_active_user
from app.utils.validators import validate_object_id
from app.utils.file_handler import save_upload_file, delete_file
from bson import ObjectId
from datetime import datetime
import os

router = APIRouter()


@router.post("/files/upload", response_model=FileUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile = File(...),
    related_to: str = None,
    related_id: str = None,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Upload a file"""
    # Save file to disk
    try:
        filename, file_path, file_size = await save_upload_file(file, subfolder="general")
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error uploading file: {str(e)}"
        )
    
    # Create file record in database
    file_dict = {
        "filename": filename,
        "original_filename": file.filename,
        "file_type": file.content_type,
        "file_size": file_size,
        "file_path": file_path,
        "uploaded_by": current_user["_id"],
        "uploaded_at": datetime.utcnow(),
        "related_to": related_to,
        "related_id": ObjectId(related_id) if related_id and ObjectId.is_valid(related_id) else None
    }
    
    result = await db.files.insert_one(file_dict)
    file_id = str(result.inserted_id)
    
    return {
        "_id": file_id,  # For backward compatibility
        "file_id": file_id,
        "filename": filename,
        "file_type": file.content_type,
        "file_size": file_size,
        "upload_url": f"/api/files/{file_id}"
    }


@router.get("/files/{file_id}")
async def download_file(
    file_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Download a file"""
    file_object_id = validate_object_id(file_id, "File ID")
    
    file_record = await db.files.find_one({"_id": file_object_id})
    if not file_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # Check if file exists on disk
    if not os.path.exists(file_record["file_path"]):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found on server"
        )
    
    # Return file
    return FileResponse(
        path=file_record["file_path"],
        filename=file_record["original_filename"],
        media_type=file_record.get("file_type", "application/octet-stream")
    )


@router.delete("/files/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_file_endpoint(
    file_id: str,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Delete a file"""
    file_object_id = validate_object_id(file_id, "File ID")
    
    file_record = await db.files.find_one({"_id": file_object_id})
    if not file_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # Check permissions (only uploader, instructor, or admin can delete)
    if current_user["role"] not in ["admin", "instructor"]:
        if str(file_record["uploaded_by"]) != str(current_user["_id"]):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
    
    # Delete from disk
    await delete_file(file_record["file_path"])
    
    # Delete from database
    await db.files.delete_one({"_id": file_object_id})
    
    return None


@router.get("/files/user/me", response_model=list)
async def get_my_files(
    skip: int = 0,
    limit: int = 20,
    current_user: dict = Depends(get_current_active_user),
    db=Depends(get_database)
):
    """Get current user's uploaded files"""
    files = await db.files.find(
        {"uploaded_by": current_user["_id"]}
    ).sort("uploaded_at", -1).skip(skip).limit(limit).to_list(length=limit)
    
    result = []
    for file_record in files:
        result.append({
            "id": str(file_record["_id"]),
            "filename": file_record.get("filename", ""),
            "original_filename": file_record.get("original_filename", ""),
            "file_type": file_record.get("file_type", ""),
            "file_size": file_record.get("file_size", 0),
            "uploaded_at": file_record.get("uploaded_at"),
            "related_to": file_record.get("related_to"),
            "download_url": f"/api/files/{str(file_record['_id'])}"
        })
    
    return result

