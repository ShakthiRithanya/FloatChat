"""
Visualization service for generating plots
"""
import plotly.graph_objects as go
import plotly.express as px
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
import numpy as np

from models.argo import ArgoFloat, ArgoProfile


async def create_plot(
    plot_type: str,
    float_id: Optional[str] = None,
    profile_id: Optional[str] = None,
    parameters: List[str] = ["temperature", "salinity"],
    db: Session = None
) -> Dict[str, Any]:
    """
    Create visualization plot
    """
    
    if plot_type == "profile":
        return await create_profile_plot(profile_id, parameters, db)
    
    elif plot_type == "trajectory":
        return await create_trajectory_plot(float_id, db)
    
    elif plot_type == "comparison":
        return await create_comparison_plot(float_id, parameters, db)
    
    else:
        raise ValueError(f"Unknown plot type: {plot_type}")


async def create_profile_plot(
    profile_id: str,
    parameters: List[str],
    db: Session
) -> Dict[str, Any]:
    """
    Create depth profile plot
    """
    profile = db.query(ArgoProfile).filter(ArgoProfile.profile_id == profile_id).first()
    
    if not profile or not profile.measurements:
        return {"error": "Profile not found or no measurements available"}
    
    measurements = profile.measurements
    
    # Create figure
    fig = go.Figure()
    
    # Add traces for each parameter
    depth = measurements.get("depth", [])
    
    for param in parameters:
        if param in measurements:
            values = measurements[param]
            
            # Filter out NaN values
            valid_idx = ~np.isnan(values)
            depth_valid = np.array(depth)[valid_idx]
            values_valid = np.array(values)[valid_idx]
            
            fig.add_trace(go.Scatter(
                x=values_valid,
                y=depth_valid,
                mode='lines+markers',
                name=param.capitalize(),
                line=dict(width=2)
            ))
    
    # Update layout
    fig.update_layout(
        title=f"Profile {profile_id}",
        xaxis_title="Value",
        yaxis_title="Depth (m)",
        yaxis=dict(autorange="reversed"),  # Depth increases downward
        hovermode='closest',
        template="plotly_white"
    )
    
    return fig.to_dict()


async def create_trajectory_plot(float_id: str, db: Session) -> Dict[str, Any]:
    """
    Create float trajectory map
    """
    float_obj = db.query(ArgoFloat).filter(ArgoFloat.float_id == float_id).first()
    
    if not float_obj:
        return {"error": "Float not found"}
    
    profiles = db.query(ArgoProfile).filter(
        ArgoProfile.float_id == float_obj.id
    ).order_by(ArgoProfile.measurement_date).all()
    
    if not profiles:
        return {"error": "No profiles found"}
    
    # Extract coordinates
    lats = [p.latitude for p in profiles if p.latitude]
    lons = [p.longitude for p in profiles if p.longitude]
    dates = [p.measurement_date.strftime("%Y-%m-%d") if p.measurement_date else "Unknown" for p in profiles]
    
    # Create map
    fig = go.Figure()
    
    # Add trajectory line
    fig.add_trace(go.Scattergeo(
        lon=lons,
        lat=lats,
        mode='lines+markers',
        line=dict(width=2, color='blue'),
        marker=dict(size=6, color='red'),
        text=dates,
        hovertemplate='<b>Date:</b> %{text}<br><b>Lat:</b> %{lat}<br><b>Lon:</b> %{lon}<extra></extra>'
    ))
    
    fig.update_layout(
        title=f"Trajectory of Float {float_id}",
        geo=dict(
            projection_type='natural earth',
            showland=True,
            landcolor='lightgray',
            coastlinecolor='white'
        ),
        template="plotly_white"
    )
    
    return fig.to_dict()


async def create_comparison_plot(
    float_id: str,
    parameters: List[str],
    db: Session
) -> Dict[str, Any]:
    """
    Create time-series comparison plot
    """
    float_obj = db.query(ArgoFloat).filter(ArgoFloat.float_id == float_id).first()
    
    if not float_obj:
        return {"error": "Float not found"}
    
    profiles = db.query(ArgoProfile).filter(
        ArgoProfile.float_id == float_obj.id
    ).order_by(ArgoProfile.measurement_date).all()
    
    if not profiles:
        return {"error": "No profiles found"}
    
    # Create figure with subplots
    fig = go.Figure()
    
    for param in parameters:
        dates = []
        values = []
        
        for profile in profiles:
            if profile.measurements and param in profile.measurements:
                param_data = profile.measurements[param]
                if param_data and len(param_data) > 0:
                    # Use surface value (first non-NaN)
                    valid_values = [v for v in param_data if not np.isnan(v)]
                    if valid_values and profile.measurement_date:
                        dates.append(profile.measurement_date)
                        values.append(valid_values[0])
        
        if dates and values:
            fig.add_trace(go.Scatter(
                x=dates,
                y=values,
                mode='lines+markers',
                name=param.capitalize(),
                line=dict(width=2)
            ))
    
    fig.update_layout(
        title=f"Parameter Comparison - Float {float_id}",
        xaxis_title="Date",
        yaxis_title="Value",
        hovermode='x unified',
        template="plotly_white"
    )
    
    return fig.to_dict()


async def create_heatmap(
    parameter: str,
    depth: Optional[float],
    start_date: Optional[str],
    end_date: Optional[str],
    db: Session
) -> Dict[str, Any]:
    """
    Create spatial heatmap for a parameter
    """
    # Query profiles
    query = db.query(ArgoProfile)
    
    if start_date:
        query = query.filter(ArgoProfile.measurement_date >= start_date)
    if end_date:
        query = query.filter(ArgoProfile.measurement_date <= end_date)
    
    profiles = query.all()
    
    if not profiles:
        return {"error": "No data found for specified criteria"}
    
    # Extract data
    lats, lons, values = [], [], []
    
    for profile in profiles:
        if profile.measurements and parameter in profile.measurements:
            param_data = profile.measurements[parameter]
            if param_data:
                # Use surface value or specified depth
                valid_values = [v for v in param_data if not np.isnan(v)]
                if valid_values:
                    lats.append(profile.latitude)
                    lons.append(profile.longitude)
                    values.append(valid_values[0])
    
    # Create heatmap
    fig = go.Figure(go.Densitymapbox(
        lat=lats,
        lon=lons,
        z=values,
        radius=20,
        colorscale='Viridis',
        showscale=True
    ))
    
    fig.update_layout(
        title=f"{parameter.capitalize()} Heatmap",
        mapbox=dict(
            style='open-street-map',
            center=dict(lat=np.mean(lats), lon=np.mean(lons)),
            zoom=3
        ),
        template="plotly_white"
    )
    
    return fig.to_dict()
