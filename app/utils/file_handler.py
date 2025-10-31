import os
import aiofiles
from fastapi import UploadFile, HTTPException, status
from typing import Optional
import secrets
from app.config import settings
from app.utils.validators import validate_file_size, validate_file_type


ALLOWED_EXTENSIONS = {
    "documents": ["pdf", "doc", "docx", "txt", "rtf", "odt"],
    "images": ["jpg", "jpeg", "png", "gif", "webp", "svg"],
    "videos": ["mp4", "avi", "mov", "wmv", "flv", "webm"],
    "archives": ["zip", "rar", "7z", "tar", "gz"]
}

ALL_ALLOWED_EXTENSIONS = []
for exts in ALLOWED_EXTENSIONS.values():
    ALL_ALLOWED_EXTENSIONS.extend(exts)


async def save_upload_file(
    upload_file: UploadFile,
    subfolder: str = "",
    allowed_types: Optional[list] = None
) -> tuple[str, str, int]:
    """
    Save uploaded file to disk
    Returns: (filename, file_path, file_size)
    """
    # Validate file type
    if allowed_types is None:
        allowed_types = ALL_ALLOWED_EXTENSIONS
    
    if not validate_file_type(upload_file.filename, allowed_types):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not allowed. Allowed types: {', '.join(allowed_types)}"
        )
    
    # Generate unique filename
    file_extension = upload_file.filename.split(".")[-1]
    unique_filename = f"{secrets.token_urlsafe(16)}.{file_extension}"
    
    # Create subfolder if specified
    upload_path = os.path.join(settings.UPLOAD_DIR, subfolder)
    os.makedirs(upload_path, exist_ok=True)
    
    file_path = os.path.join(upload_path, unique_filename)
    
    # Save file
    file_size = 0
    async with aiofiles.open(file_path, 'wb') as f:
        while chunk := await upload_file.read(8192):  # Read in chunks
            file_size += len(chunk)
            
            # Validate file size
            if file_size > settings.MAX_FILE_SIZE:
                # Delete partial file
                await f.close()
                if os.path.exists(file_path):
                    os.remove(file_path)
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail=f"File too large. Maximum size: {settings.MAX_FILE_SIZE} bytes"
                )
            
            await f.write(chunk)
    
    return unique_filename, file_path, file_size


async def delete_file(file_path: str) -> bool:
    """Delete file from disk"""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False
    except Exception as e:
        print(f"Error deleting file: {e}")
        return False


def get_file_type_category(filename: str) -> str:
    """Get file type category"""
    extension = filename.split(".")[-1].lower()
    
    for category, extensions in ALLOWED_EXTENSIONS.items():
        if extension in extensions:
            return category
    
    return "other"

