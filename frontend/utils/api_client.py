"""
API Client for backend communication
"""
import requests
from typing import Optional, Dict, Any, List
import os

# Backend URL from environment or default
API_BASE_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")


def get_system_status() -> Optional[Dict[str, Any]]:
    """Get system status from backend"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/status", timeout=2)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        # Return cached/default data on timeout
        return {
            "status": "timeout",
            "total_floats": 250,
            "active_floats": 172,
            "bgc_floats": 72,
            "total_profiles": 5394
        }
    except requests.exceptions.ConnectionError:
        # Return cached/default data on connection error
        return {
            "status": "offline",
            "total_floats": 250,
            "active_floats": 172,
            "bgc_floats": 72,
            "total_profiles": 5394
        }
    except Exception as e:
        print(f"Error getting system status: {e}")
        return {
            "status": "error",
            "total_floats": 250,
            "active_floats": 172,
            "bgc_floats": 72,
            "total_profiles": 5394
        }


def query_natural_language(
    query: str,
    session_id: Optional[str] = None,
    max_results: int = 10
) -> Optional[Dict[str, Any]]:
    """Query backend with natural language"""
    try:
        payload = {
            "query": query,
            "session_id": session_id,
            "max_results": max_results,
            "include_context": True
        }
        
        response = requests.post(
            f"{API_BASE_URL}/api/query/natural-language",
            json=payload,
            timeout=120
        )
        response.raise_for_status()
        return response.json()
    
    except Exception as e:
        print(f"Error querying backend: {e}")
        return None


def get_floats(
    status: Optional[str] = None,
    has_bgc: Optional[bool] = None,
    limit: int = 100
) -> Optional[Dict[str, Any]]:
    """Get ARGO floats"""
    try:
        params = {"limit": limit}
        if status:
            params["status"] = status
        if has_bgc is not None:
            params["has_bgc"] = has_bgc
        
        response = requests.get(
            f"{API_BASE_URL}/api/query/floats",
            params=params,
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    
    except Exception as e:
        print(f"Error getting floats: {e}")
        return None


def get_float_map_data(
    status: Optional[str] = None,
    has_bgc: Optional[bool] = None
) -> Optional[Dict[str, Any]]:
    """Get float locations for map"""
    try:
        params = {}
        if status:
            params["status"] = status
        if has_bgc is not None:
            params["has_bgc"] = has_bgc
        
        response = requests.get(
            f"{API_BASE_URL}/api/visualize/map/floats",
            params=params,
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    
    except Exception as e:
        print(f"Error getting map data: {e}")
        return None


def get_float_trajectory(float_id: str) -> Optional[Dict[str, Any]]:
    """Get trajectory for a float"""
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/visualize/trajectory/{float_id}",
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    
    except Exception as e:
        print(f"Error getting trajectory: {e}")
        return None


def upload_netcdf(file) -> Optional[Dict[str, Any]]:
    """Upload NetCDF file"""
    try:
        files = {"file": file}
        response = requests.post(
            f"{API_BASE_URL}/api/ingest/upload",
            files=files,
            timeout=60
        )
        response.raise_for_status()
        return response.json()
    
    except Exception as e:
        print(f"Error uploading file: {e}")
        return None


def generate_plot(
    plot_type: str,
    float_id: Optional[str] = None,
    profile_id: Optional[str] = None,
    parameters: List[str] = ["temperature", "salinity"]
) -> Optional[Dict[str, Any]]:
    """Generate visualization plot"""
    try:
        payload = {
            "plot_type": plot_type,
            "float_id": float_id,
            "profile_id": profile_id,
            "parameters": parameters
        }
        
        response = requests.post(
            f"{API_BASE_URL}/api/visualize/generate-plot",
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    
    except Exception as e:
        print(f"Error generating plot: {e}")
        return None
