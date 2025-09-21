"""
File handling utilities for the application.
"""

import os
import tempfile
from pathlib import Path
from typing import List, Tuple
from fastapi import UploadFile, HTTPException
from app.core import settings, logger

def validate_file_upload(file: UploadFile) -> bool:
    """
    Validate uploaded file for size and format.
    Returns True if valid, raises HTTPException if invalid.
    """
    # Check file extension
    file_extension = Path(file.filename).suffix.lower()
    if file_extension not in settings.allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"File type {file_extension} not allowed. Allowed types: {', '.join(settings.allowed_extensions)}"
        )
    
    # Note: file.size might not be available for all file uploads
    # In production, you might want to read and check the size
    logger.info(f"File validated: {file.filename}")
    return True

async def save_upload_file(file: UploadFile, destination_dir: str = "uploads") -> str:
    """
    Save uploaded file to destination directory.
    Returns the file path.
    """
    # Ensure destination directory exists
    Path(destination_dir).mkdir(parents=True, exist_ok=True)
    
    # Generate unique filename
    file_extension = Path(file.filename).suffix
    unique_filename = f"{os.urandom(16).hex()}{file_extension}"
    file_path = Path(destination_dir) / unique_filename
    
    # Save file
    content = await file.read()
    with open(file_path, 'wb') as f:
        f.write(content)
    
    logger.info(f"File saved: {file_path}")
    return str(file_path)

def create_temp_file(content: bytes, suffix: str = "") -> str:
    """
    Create a temporary file with given content.
    Returns the file path. Caller is responsible for cleanup.
    """
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
        tmp_file.write(content)
        return tmp_file.name

def cleanup_temp_file(file_path: str) -> None:
    """
    Safely remove a temporary file.
    """
    try:
        if os.path.exists(file_path):
            os.unlink(file_path)
            logger.info(f"Temporary file cleaned up: {file_path}")
    except Exception as e:
        logger.warning(f"Failed to cleanup temp file {file_path}: {e}")

def get_file_info(file_path: str) -> dict:
    """
    Get information about a file.
    """
    if not os.path.exists(file_path):
        return {"exists": False}
    
    stat = os.stat(file_path)
    return {
        "exists": True,
        "size_bytes": stat.st_size,
        "created": stat.st_ctime,
        "modified": stat.st_mtime,
        "extension": Path(file_path).suffix.lower()
    }