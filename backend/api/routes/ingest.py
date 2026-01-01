"""
Data ingestion endpoints for ARGO NetCDF files
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from core.database import get_db
from core.config import settings
from typing import List
import os
import shutil
from datetime import datetime

router = APIRouter()


@router.post("/upload")
async def upload_netcdf(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload and process ARGO NetCDF file
    """
    # Validate file extension
    if not file.filename.endswith('.nc'):
        raise HTTPException(status_code=400, detail="Only NetCDF (.nc) files are allowed")
    
    # Check file size
    file_size = 0
    chunk_size = 1024 * 1024  # 1MB chunks
    
    # Save file
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    safe_filename = f"{timestamp}_{file.filename}"
    file_path = os.path.join(settings.NETCDF_DIR, safe_filename)
    
    try:
        with open(file_path, "wb") as buffer:
            while chunk := await file.read(chunk_size):
                file_size += len(chunk)
                if file_size > settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024:
                    os.remove(file_path)
                    raise HTTPException(
                        status_code=413,
                        detail=f"File too large. Max size: {settings.MAX_UPLOAD_SIZE_MB}MB"
                    )
                buffer.write(chunk)
        
        # Process file in background
        from services.data_processor import process_netcdf_file
        background_tasks.add_task(process_netcdf_file, file_path, db)
        
        return {
            "message": "File uploaded successfully",
            "filename": safe_filename,
            "size_mb": round(file_size / (1024 * 1024), 2),
            "status": "processing",
            "file_path": file_path
        }
    
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.post("/bulk-upload")
async def bulk_upload_netcdf(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload multiple ARGO NetCDF files
    """
    results = []
    
    for file in files:
        try:
            result = await upload_netcdf(background_tasks, file, db)
            results.append({"filename": file.filename, "status": "success", "details": result})
        except Exception as e:
            results.append({"filename": file.filename, "status": "failed", "error": str(e)})
    
    return {
        "total_files": len(files),
        "results": results
    }


@router.get("/processing-status")
async def get_processing_status(db: Session = Depends(get_db)):
    """
    Get status of data processing jobs
    """
    # This would integrate with a task queue like Celery in production
    return {
        "message": "Processing status endpoint",
        "note": "Integrate with task queue for production"
    }


@router.post("/fetch-from-ftp")
async def fetch_from_ftp(
    background_tasks: BackgroundTasks,
    float_id: str,
    db: Session = Depends(get_db)
):
    """
    Fetch ARGO data directly from FTP server
    """
    try:
        from services.ftp_fetcher import fetch_argo_float_data
        background_tasks.add_task(fetch_argo_float_data, float_id, db)
        
        return {
            "message": f"Fetching data for float {float_id}",
            "status": "initiated",
            "float_id": float_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"FTP fetch failed: {str(e)}")
