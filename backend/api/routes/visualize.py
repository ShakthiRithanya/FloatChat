"""
Visualization endpoints for generating plots and maps
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from core.database import get_db
from typing import Optional, List
import json

router = APIRouter()


class PlotRequest(BaseModel):
    """Plot generation request"""
    plot_type: str  # profile, trajectory, comparison, heatmap
    float_id: Optional[str] = None
    profile_id: Optional[str] = None
    parameters: Optional[List[str]] = ["temperature", "salinity"]
    start_date: Optional[str] = None
    end_date: Optional[str] = None


@router.post("/generate-plot")
async def generate_plot(
    request: PlotRequest,
    db: Session = Depends(get_db)
):
    """
    Generate visualization plot
    """
    try:
        from services.visualization import create_plot
        
        plot_data = await create_plot(
            plot_type=request.plot_type,
            float_id=request.float_id,
            profile_id=request.profile_id,
            parameters=request.parameters,
            db=db
        )
        
        return {
            "plot_type": request.plot_type,
            "plot_data": plot_data,
            "format": "plotly_json"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Plot generation failed: {str(e)}")


@router.get("/map/floats")
async def get_float_map_data(
    status: Optional[str] = None,
    has_bgc: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """
    Get ARGO float locations for map visualization
    """
    from models.argo import ArgoFloat
    
    query = db.query(ArgoFloat).filter(
        ArgoFloat.latitude.isnot(None),
        ArgoFloat.longitude.isnot(None)
    )
    
    if status:
        query = query.filter(ArgoFloat.status == status)
    if has_bgc is not None:
        query = query.filter(ArgoFloat.has_bgc == (1 if has_bgc else 0))
    
    floats = query.all()
    
    # Format for map visualization
    features = [
        {
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [f.longitude, f.latitude]
            },
            "properties": {
                "float_id": f.float_id,
                "wmo_id": f.wmo_id,
                "status": f.status,
                "has_bgc": bool(f.has_bgc),
                "last_update": f.last_update.isoformat() if f.last_update else None
            }
        }
        for f in floats
    ]
    
    return {
        "type": "FeatureCollection",
        "features": features,
        "total_floats": len(features)
    }


@router.get("/trajectory/{float_id}")
async def get_float_trajectory(
    float_id: str,
    db: Session = Depends(get_db)
):
    """
    Get trajectory data for a specific float
    """
    from models.argo import ArgoFloat, ArgoProfile
    
    float_obj = db.query(ArgoFloat).filter(ArgoFloat.float_id == float_id).first()
    if not float_obj:
        raise HTTPException(status_code=404, detail=f"Float {float_id} not found")
    
    profiles = db.query(ArgoProfile)\
        .filter(ArgoProfile.float_id == float_obj.id)\
        .order_by(ArgoProfile.measurement_date)\
        .all()
    
    trajectory = [
        {
            "lat": p.latitude,
            "lon": p.longitude,
            "date": p.measurement_date.isoformat() if p.measurement_date else None,
            "cycle": p.cycle_number
        }
        for p in profiles
        if p.latitude and p.longitude
    ]
    
    return {
        "float_id": float_id,
        "trajectory": trajectory,
        "total_points": len(trajectory)
    }


@router.get("/profile/{profile_id}")
async def get_profile_visualization_data(
    profile_id: str,
    db: Session = Depends(get_db)
):
    """
    Get profile data for depth-parameter visualization
    """
    from models.argo import ArgoProfile
    
    profile = db.query(ArgoProfile).filter(ArgoProfile.profile_id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail=f"Profile {profile_id} not found")
    
    return {
        "profile_id": profile_id,
        "measurement_date": profile.measurement_date.isoformat() if profile.measurement_date else None,
        "location": {
            "latitude": profile.latitude,
            "longitude": profile.longitude
        },
        "measurements": profile.measurements,
        "bgc_data": profile.bgc_data,
        "data_mode": profile.data_mode
    }


@router.post("/heatmap")
async def generate_heatmap(
    parameter: str = "temperature",
    depth: Optional[float] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Generate heatmap data for a specific parameter
    """
    try:
        from services.visualization import create_heatmap
        
        heatmap_data = await create_heatmap(
            parameter=parameter,
            depth=depth,
            start_date=start_date,
            end_date=end_date,
            db=db
        )
        
        return {
            "parameter": parameter,
            "depth": depth,
            "heatmap_data": heatmap_data
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Heatmap generation failed: {str(e)}")
