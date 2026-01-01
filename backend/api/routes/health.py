"""
Health check and system status endpoints
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from core.database import get_db
from datetime import datetime
import psutil

router = APIRouter()


@router.get("/health")
async def health_check():
    """Basic health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "FloatChat API"
    }


@router.get("/status")
async def system_status(db: Session = Depends(get_db)):
    """Detailed system status with ARGO float statistics"""
    from models.argo import ArgoFloat, ArgoProfile
    
    try:
        # Database stats
        total_floats = db.query(ArgoFloat).count()
        active_floats = db.query(ArgoFloat).filter(ArgoFloat.status == "active").count()
        bgc_floats = db.query(ArgoFloat).filter(ArgoFloat.has_bgc == 1).count()
        total_profiles = db.query(ArgoProfile).count()
        
        # System resources
        try:
            cpu_percent = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            system_info = {
                "cpu_percent": cpu_percent,
                "memory_percent": memory.percent,
                "memory_available_gb": round(memory.available / (1024**3), 2),
                "disk_percent": disk.percent,
                "disk_free_gb": round(disk.free / (1024**3), 2)
            }
        except:
            system_info = None
        
        response = {
            "status": "operational",
            "timestamp": datetime.utcnow().isoformat(),
            "total_floats": total_floats,
            "active_floats": active_floats,
            "bgc_floats": bgc_floats,
            "total_profiles": total_profiles,
            "database": {
                "connected": True,
                "floats": total_floats,
                "profiles": total_profiles
            }
        }
        
        if system_info:
            response["system"] = system_info
        
        return response
        
    except Exception as e:
        return {
            "status": "degraded",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat(),
            "total_floats": 0,
            "active_floats": 0,
            "bgc_floats": 0,
            "total_profiles": 0
        }
