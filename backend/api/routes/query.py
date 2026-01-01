"""
Query endpoints with RAG pipeline integration
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from core.database import get_db
from typing import Optional, List, Dict, Any
from datetime import datetime

router = APIRouter()


class QueryRequest(BaseModel):
    """Natural language query request"""
    query: str
    session_id: Optional[str] = None
    max_results: Optional[int] = 10
    include_context: Optional[bool] = True


class QueryResponse(BaseModel):
    """Query response with RAG results"""
    query: str
    answer: str
    data: Optional[List[Dict[str, Any]]] = None
    context: Optional[List[str]] = None
    execution_time_ms: float
    timestamp: str


@router.post("/natural-language", response_model=QueryResponse)
async def natural_language_query(
    request: QueryRequest,
    db: Session = Depends(get_db)
):
    """
    Process natural language query using RAG pipeline
    
    Example queries:
    - "Show me salinity profiles near the equator in March 2023"
    - "List active ARGO floats near 10°N, 75°E"
    - "Plot temperature variation with depth for float ID 2903321"
    """
    start_time = datetime.utcnow()
    
    try:
        from services.rag_pipeline import process_query
        from models.argo import QueryLog
        
        # Process query through RAG pipeline
        result = await process_query(request.query, db, request.max_results)
        
        # Calculate execution time
        execution_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        # Log query
        query_log = QueryLog(
            query_text=request.query,
            query_type="natural_language",
            results_count=len(result.get("data", [])),
            execution_time_ms=execution_time,
            user_session=request.session_id,
            retrieved_contexts=result.get("context"),
            llm_response=result.get("answer"),
            success=1
        )
        db.add(query_log)
        db.commit()
        
        return QueryResponse(
            query=request.query,
            answer=result.get("answer", ""),
            data=result.get("data"),
            context=result.get("context") if request.include_context else None,
            execution_time_ms=execution_time,
            timestamp=datetime.utcnow().isoformat()
        )
    
    except Exception as e:
        # Log error
        execution_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        from models.argo import QueryLog
        query_log = QueryLog(
            query_text=request.query,
            query_type="natural_language",
            execution_time_ms=execution_time,
            user_session=request.session_id,
            success=0,
            error_message=str(e)
        )
        db.add(query_log)
        db.commit()
        
        raise HTTPException(status_code=500, detail=f"Query processing failed: {str(e)}")


@router.get("/floats")
async def get_floats(
    status: Optional[str] = None,
    has_bgc: Optional[bool] = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """
    Get ARGO floats with filters
    """
    from models.argo import ArgoFloat
    
    query = db.query(ArgoFloat)
    
    if status:
        query = query.filter(ArgoFloat.status == status)
    if has_bgc is not None:
        query = query.filter(ArgoFloat.has_bgc == (1 if has_bgc else 0))
    
    total = query.count()
    floats = query.offset(offset).limit(limit).all()
    
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "floats": [
            {
                "id": f.id,
                "float_id": f.float_id,
                "wmo_id": f.wmo_id,
                "status": f.status,
                "latitude": f.latitude,
                "longitude": f.longitude,
                "last_update": f.last_update.isoformat() if f.last_update else None,
                "has_bgc": bool(f.has_bgc)
            }
            for f in floats
        ]
    }


@router.get("/floats/{float_id}/profiles")
async def get_float_profiles(
    float_id: str,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Get profiles for a specific ARGO float
    """
    from models.argo import ArgoFloat, ArgoProfile
    
    float_obj = db.query(ArgoFloat).filter(ArgoFloat.float_id == float_id).first()
    if not float_obj:
        raise HTTPException(status_code=404, detail=f"Float {float_id} not found")
    
    profiles = db.query(ArgoProfile)\
        .filter(ArgoProfile.float_id == float_obj.id)\
        .order_by(ArgoProfile.measurement_date.desc())\
        .limit(limit)\
        .all()
    
    return {
        "float_id": float_id,
        "total_profiles": len(profiles),
        "profiles": [
            {
                "profile_id": p.profile_id,
                "cycle_number": p.cycle_number,
                "measurement_date": p.measurement_date.isoformat() if p.measurement_date else None,
                "latitude": p.latitude,
                "longitude": p.longitude,
                "data_mode": p.data_mode,
                "has_bgc": bool(p.bgc_data)
            }
            for p in profiles
        ]
    }


@router.get("/search/location")
async def search_by_location(
    lat: float,
    lon: float,
    radius_km: float = 100,
    db: Session = Depends(get_db)
):
    """
    Search ARGO floats by location (within radius)
    """
    from models.argo import ArgoFloat
    from sqlalchemy import func
    
    # Haversine formula for distance calculation
    # Simplified for demonstration - use PostGIS for production
    floats = db.query(ArgoFloat).filter(
        ArgoFloat.latitude.between(lat - radius_km/111, lat + radius_km/111),
        ArgoFloat.longitude.between(lon - radius_km/111, lon + radius_km/111)
    ).all()
    
    return {
        "search_center": {"lat": lat, "lon": lon},
        "radius_km": radius_km,
        "results_count": len(floats),
        "floats": [
            {
                "float_id": f.float_id,
                "latitude": f.latitude,
                "longitude": f.longitude,
                "status": f.status
            }
            for f in floats
        ]
    }
