"""
NetCDF data processor for ARGO files
"""
import xarray as xr
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
import os

from core.config import settings
from models.argo import ArgoFloat, ArgoProfile, DatasetMetadata
from services.vector_store import vector_store


async def process_netcdf_file(file_path: str, db: Session):
    """
    Process ARGO NetCDF file and store in database
    """
    print(f"Processing NetCDF file: {file_path}")
    
    try:
        # Open NetCDF file
        ds = xr.open_dataset(file_path)
        
        # Extract float metadata
        float_data = extract_float_metadata(ds)
        
        # Check if float exists
        float_obj = db.query(ArgoFloat).filter(
            ArgoFloat.float_id == float_data["float_id"]
        ).first()
        
        if not float_obj:
            # Create new float
            float_obj = ArgoFloat(**float_data)
            db.add(float_obj)
            db.commit()
            db.refresh(float_obj)
            print(f"Created new float: {float_data['float_id']}")
        else:
            # Update existing float
            for key, value in float_data.items():
                setattr(float_obj, key, value)
            db.commit()
            print(f"Updated float: {float_data['float_id']}")
        
        # Extract and store profiles
        profiles = extract_profiles(ds, float_obj.id, file_path)
        
        for profile_data in profiles:
            # Check if profile exists
            existing_profile = db.query(ArgoProfile).filter(
                ArgoProfile.profile_id == profile_data["profile_id"]
            ).first()
            
            if not existing_profile:
                profile_obj = ArgoProfile(**profile_data)
                db.add(profile_obj)
                
                # Create metadata for vector search
                metadata = create_profile_metadata(profile_data, float_data)
                db.add(metadata)
        
        db.commit()
        
        # Generate embeddings for vector search
        await generate_embeddings(float_obj, db)
        
        # Save to Parquet for efficient querying
        save_to_parquet(ds, float_data["float_id"])
        
        ds.close()
        print(f"Successfully processed {file_path}")
        
    except Exception as e:
        print(f"Error processing NetCDF file: {e}")
        raise


def extract_float_metadata(ds: xr.Dataset) -> Dict[str, Any]:
    """Extract float metadata from NetCDF dataset"""
    
    # Get platform number
    platform_number = str(ds.attrs.get("platform_number", "unknown"))
    
    # Get latest position
    if "LATITUDE" in ds.variables and "LONGITUDE" in ds.variables:
        lats = ds["LATITUDE"].values
        lons = ds["LONGITUDE"].values
        
        # Get last valid position
        valid_idx = ~(np.isnan(lats) | np.isnan(lons))
        if np.any(valid_idx):
            lat = float(lats[valid_idx][-1])
            lon = float(lons[valid_idx][-1])
        else:
            lat, lon = None, None
    else:
        lat, lon = None, None
    
    # Check capabilities
    has_temp = "TEMP" in ds.variables or "TEMPERATURE" in ds.variables
    has_sal = "PSAL" in ds.variables or "SALINITY" in ds.variables
    has_bgc = any(var in ds.variables for var in ["DOXY", "CHLA", "BBP700", "PH_IN_SITU_TOTAL"])
    
    return {
        "float_id": platform_number,
        "platform_number": platform_number,
        "wmo_id": platform_number,
        "status": "active",
        "latitude": lat,
        "longitude": lon,
        "program": ds.attrs.get("program", "ARGO"),
        "project": ds.attrs.get("project", ""),
        "data_center": ds.attrs.get("data_center", ""),
        "has_temperature": 1 if has_temp else 0,
        "has_salinity": 1 if has_sal else 0,
        "has_bgc": 1 if has_bgc else 0,
        "last_update": datetime.utcnow()
    }


def extract_profiles(ds: xr.Dataset, float_db_id: int, file_path: str) -> list:
    """Extract profile data from NetCDF dataset"""
    
    profiles = []
    
    # Get number of profiles
    if "N_PROF" in ds.dims:
        n_profiles = ds.dims["N_PROF"]
    else:
        n_profiles = 1
    
    for i in range(n_profiles):
        try:
            # Extract profile data
            if n_profiles > 1:
                lat = float(ds["LATITUDE"].values[i]) if "LATITUDE" in ds.variables else None
                lon = float(ds["LONGITUDE"].values[i]) if "LONGITUDE" in ds.variables else None
                
                if "JULD" in ds.variables:
                    date = pd.to_datetime(ds["JULD"].values[i], unit='D', origin='1950-01-01')
                else:
                    date = None
            else:
                lat = float(ds["LATITUDE"].values) if "LATITUDE" in ds.variables else None
                lon = float(ds["LONGITUDE"].values) if "LONGITUDE" in ds.variables else None
                date = None
            
            # Skip if no valid position
            if lat is None or lon is None or np.isnan(lat) or np.isnan(lon):
                continue
            
            # Extract measurements
            measurements = {}
            
            if "PRES" in ds.variables:
                measurements["depth"] = ds["PRES"].values[i].tolist() if n_profiles > 1 else ds["PRES"].values.tolist()
            
            if "TEMP" in ds.variables:
                measurements["temperature"] = ds["TEMP"].values[i].tolist() if n_profiles > 1 else ds["TEMP"].values.tolist()
            
            if "PSAL" in ds.variables:
                measurements["salinity"] = ds["PSAL"].values[i].tolist() if n_profiles > 1 else ds["PSAL"].values.tolist()
            
            # BGC parameters
            bgc_data = {}
            if "DOXY" in ds.variables:
                bgc_data["oxygen"] = ds["DOXY"].values[i].tolist() if n_profiles > 1 else ds["DOXY"].values.tolist()
            
            if "CHLA" in ds.variables:
                bgc_data["chlorophyll"] = ds["CHLA"].values[i].tolist() if n_profiles > 1 else ds["CHLA"].values.tolist()
            
            profile_id = f"{ds.attrs.get('platform_number', 'unknown')}_cycle_{i}"
            
            profiles.append({
                "profile_id": profile_id,
                "float_id": float_db_id,
                "cycle_number": i,
                "measurement_date": date,
                "latitude": lat,
                "longitude": lon,
                "measurements": measurements,
                "bgc_data": bgc_data if bgc_data else None,
                "data_mode": "R",
                "netcdf_file": file_path
            })
        
        except Exception as e:
            print(f"Error extracting profile {i}: {e}")
            continue
    
    return profiles


def create_profile_metadata(profile_data: Dict, float_data: Dict) -> DatasetMetadata:
    """Create metadata entry for vector search"""
    
    # Create descriptive text
    params = []
    if profile_data.get("measurements", {}).get("temperature"):
        params.append("temperature")
    if profile_data.get("measurements", {}).get("salinity"):
        params.append("salinity")
    if profile_data.get("bgc_data"):
        params.extend(profile_data["bgc_data"].keys())
    
    description = f"ARGO float {float_data['float_id']} profile at {profile_data['latitude']:.2f}°N, {profile_data['longitude']:.2f}°E"
    if profile_data.get("measurement_date"):
        description += f" on {profile_data['measurement_date'].strftime('%Y-%m-%d')}"
    description += f" measuring {', '.join(params)}"
    
    # Calculate statistics
    measurements = profile_data.get("measurements", {})
    temp_data = measurements.get("temperature", [])
    sal_data = measurements.get("salinity", [])
    depth_data = measurements.get("depth", [])
    
    # Filter out NaN values
    temp_valid = [t for t in temp_data if not np.isnan(t)] if temp_data else []
    sal_valid = [s for s in sal_data if not np.isnan(s)] if sal_data else []
    depth_valid = [d for d in depth_data if not np.isnan(d)] if depth_data else []
    
    return DatasetMetadata(
        float_id=float_data["float_id"],
        profile_id=profile_data["profile_id"],
        description=description,
        region="Indian Ocean",  # TODO: Determine region from coordinates
        time_period=profile_data.get("measurement_date").strftime("%Y-%m") if profile_data.get("measurement_date") else None,
        parameters=",".join(params),
        embedding_id=f"emb_{profile_data['profile_id']}",
        temp_min=float(np.min(temp_valid)) if temp_valid else None,
        temp_max=float(np.max(temp_valid)) if temp_valid else None,
        temp_mean=float(np.mean(temp_valid)) if temp_valid else None,
        sal_min=float(np.min(sal_valid)) if sal_valid else None,
        sal_max=float(np.max(sal_valid)) if sal_valid else None,
        sal_mean=float(np.mean(sal_valid)) if sal_valid else None,
        depth_min=float(np.min(depth_valid)) if depth_valid else None,
        depth_max=float(np.max(depth_valid)) if depth_valid else None
    )


async def generate_embeddings(float_obj: ArgoFloat, db: Session):
    """Generate and store embeddings for vector search"""
    
    # Get metadata entries for this float
    metadata_entries = db.query(DatasetMetadata).filter(
        DatasetMetadata.float_id == float_obj.float_id
    ).all()
    
    if not metadata_entries:
        return
    
    # Prepare texts and metadata for vector store
    texts = [entry.description for entry in metadata_entries]
    metadata = [
        {
            "text": entry.description,
            "float_id": entry.float_id,
            "profile_id": entry.profile_id,
            "region": entry.region,
            "parameters": entry.parameters
        }
        for entry in metadata_entries
    ]
    
    # Add to vector store
    vector_store.add_documents(texts, metadata)
    vector_store.save()


def save_to_parquet(ds: xr.Dataset, float_id: str):
    """Save dataset to Parquet format for efficient querying"""
    
    try:
        # Convert to DataFrame
        df = ds.to_dataframe()
        
        # Save to Parquet
        parquet_path = os.path.join(settings.PARQUET_DIR, f"{float_id}.parquet")
        df.to_parquet(parquet_path, compression="snappy")
        
        print(f"Saved Parquet file: {parquet_path}")
    
    except Exception as e:
        print(f"Error saving Parquet: {e}")
