# FloatChat API Documentation

## Base URL
```
http://localhost:8000
```

## Authentication
Currently, the API does not require authentication. For production, implement JWT tokens.

---

## 📍 Endpoints

### Health & Status

#### GET `/api/health`
Basic health check

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-12-24T12:00:00",
  "service": "FloatChat API"
}
```

#### GET `/api/status`
Detailed system status

**Response:**
```json
{
  "status": "operational",
  "timestamp": "2025-12-24T12:00:00",
  "database": {
    "connected": true,
    "floats": 150,
    "profiles": 7500
  },
  "system": {
    "cpu_percent": 25.5,
    "memory_percent": 45.2,
    "memory_available_gb": 8.5,
    "disk_percent": 60.0,
    "disk_free_gb": 120.5
  }
}
```

---

### Data Ingestion

#### POST `/api/ingest/upload`
Upload ARGO NetCDF file

**Request:**
- Content-Type: `multipart/form-data`
- Body: `file` (NetCDF file)

**Response:**
```json
{
  "message": "File uploaded successfully",
  "filename": "20251224_120000_float_data.nc",
  "size_mb": 2.5,
  "status": "processing",
  "file_path": "./data/netcdf/20251224_120000_float_data.nc"
}
```

#### POST `/api/ingest/bulk-upload`
Upload multiple NetCDF files

**Request:**
- Content-Type: `multipart/form-data`
- Body: `files[]` (Multiple NetCDF files)

**Response:**
```json
{
  "total_files": 3,
  "results": [
    {
      "filename": "float1.nc",
      "status": "success",
      "details": {...}
    }
  ]
}
```

#### POST `/api/ingest/fetch-from-ftp`
Fetch data from ARGO FTP server

**Request:**
```json
{
  "float_id": "2903321"
}
```

**Response:**
```json
{
  "message": "Fetching data for float 2903321",
  "status": "initiated",
  "float_id": "2903321"
}
```

---

### Query & Search

#### POST `/api/query/natural-language`
Process natural language query using RAG

**Request:**
```json
{
  "query": "Show me salinity profiles near the equator in March 2023",
  "session_id": "user_session_123",
  "max_results": 10,
  "include_context": true
}
```

**Response:**
```json
{
  "query": "Show me salinity profiles near the equator in March 2023",
  "answer": "I found 5 ARGO floats with salinity measurements near the equatorial region during March 2023...",
  "data": [
    {
      "float_id": "2903321",
      "latitude": 0.5,
      "longitude": 75.0,
      "status": "active"
    }
  ],
  "context": [
    "ARGO float 2903321 profile at 0.50°N, 75.00°E measuring temperature, salinity"
  ],
  "execution_time_ms": 1250.5,
  "timestamp": "2025-12-24T12:00:00"
}
```

#### GET `/api/query/floats`
Get ARGO floats with filters

**Query Parameters:**
- `status` (optional): "active" | "inactive"
- `has_bgc` (optional): true | false
- `limit` (default: 100): Number of results
- `offset` (default: 0): Pagination offset

**Response:**
```json
{
  "total": 150,
  "limit": 100,
  "offset": 0,
  "floats": [
    {
      "id": 1,
      "float_id": "2903321",
      "wmo_id": "2903321",
      "status": "active",
      "latitude": 10.5,
      "longitude": 75.0,
      "last_update": "2025-12-24T12:00:00",
      "has_bgc": true
    }
  ]
}
```

#### GET `/api/query/floats/{float_id}/profiles`
Get profiles for a specific float

**Path Parameters:**
- `float_id`: Float identifier

**Query Parameters:**
- `limit` (default: 50): Number of profiles

**Response:**
```json
{
  "float_id": "2903321",
  "total_profiles": 50,
  "profiles": [
    {
      "profile_id": "2903321_cycle_0",
      "cycle_number": 0,
      "measurement_date": "2023-01-15T00:00:00",
      "latitude": 10.5,
      "longitude": 75.0,
      "data_mode": "R",
      "has_bgc": true
    }
  ]
}
```

#### GET `/api/query/search/location`
Search floats by location

**Query Parameters:**
- `lat`: Latitude
- `lon`: Longitude
- `radius_km` (default: 100): Search radius in kilometers

**Response:**
```json
{
  "search_center": {"lat": 10.0, "lon": 75.0},
  "radius_km": 100,
  "results_count": 5,
  "floats": [
    {
      "float_id": "2903321",
      "latitude": 10.5,
      "longitude": 75.0,
      "status": "active"
    }
  ]
}
```

---

### Visualization

#### POST `/api/visualize/generate-plot`
Generate visualization plot

**Request:**
```json
{
  "plot_type": "profile",
  "float_id": "2903321",
  "profile_id": "2903321_cycle_0",
  "parameters": ["temperature", "salinity"]
}
```

**Plot Types:**
- `profile`: Depth profile plot
- `trajectory`: Float trajectory map
- `comparison`: Time-series comparison
- `heatmap`: Spatial heatmap

**Response:**
```json
{
  "plot_type": "profile",
  "plot_data": {
    "data": [...],
    "layout": {...}
  },
  "format": "plotly_json"
}
```

#### GET `/api/visualize/map/floats`
Get float locations for map visualization (GeoJSON)

**Query Parameters:**
- `status` (optional): Filter by status
- `has_bgc` (optional): Filter by BGC capability

**Response:**
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": {
        "type": "Point",
        "coordinates": [75.0, 10.5]
      },
      "properties": {
        "float_id": "2903321",
        "wmo_id": "2903321",
        "status": "active",
        "has_bgc": true,
        "last_update": "2025-12-24T12:00:00"
      }
    }
  ],
  "total_floats": 150
}
```

#### GET `/api/visualize/trajectory/{float_id}`
Get trajectory data for a float

**Path Parameters:**
- `float_id`: Float identifier

**Response:**
```json
{
  "float_id": "2903321",
  "trajectory": [
    {
      "lat": 10.5,
      "lon": 75.0,
      "date": "2023-01-15T00:00:00",
      "cycle": 0
    }
  ],
  "total_points": 50
}
```

#### GET `/api/visualize/profile/{profile_id}`
Get profile data for visualization

**Path Parameters:**
- `profile_id`: Profile identifier

**Response:**
```json
{
  "profile_id": "2903321_cycle_0",
  "measurement_date": "2023-01-15T00:00:00",
  "location": {
    "latitude": 10.5,
    "longitude": 75.0
  },
  "measurements": {
    "depth": [0, 50, 100, 150, ...],
    "temperature": [25.5, 24.8, 23.2, ...],
    "salinity": [35.2, 35.1, 35.0, ...]
  },
  "bgc_data": {
    "oxygen": [200, 195, 190, ...],
    "chlorophyll": [0.5, 0.4, 0.3, ...]
  },
  "data_mode": "R"
}
```

#### POST `/api/visualize/heatmap`
Generate spatial heatmap

**Request:**
```json
{
  "parameter": "temperature",
  "depth": 100,
  "start_date": "2023-01-01",
  "end_date": "2023-12-31"
}
```

**Response:**
```json
{
  "parameter": "temperature",
  "depth": 100,
  "heatmap_data": {
    "data": [...],
    "layout": {...}
  }
}
```

---

## Error Responses

All endpoints may return error responses in the following format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

**Common HTTP Status Codes:**
- `200`: Success
- `400`: Bad Request (invalid parameters)
- `404`: Not Found (resource doesn't exist)
- `413`: Payload Too Large (file too big)
- `500`: Internal Server Error

---

## Rate Limiting

Currently not implemented. For production, consider:
- 100 requests per minute per IP
- 1000 requests per hour per session

---

## Data Formats

### NetCDF Files
- Must be valid ARGO NetCDF format
- Maximum size: 500 MB
- Supported variables: TEMP, PSAL, PRES, DOXY, CHLA, etc.

### Dates
- ISO 8601 format: `YYYY-MM-DDTHH:MM:SS`
- UTC timezone

### Coordinates
- Latitude: -90 to 90
- Longitude: -180 to 180

---

## Example Usage

### Python
```python
import requests

# Natural language query
response = requests.post(
    "http://localhost:8000/api/query/natural-language",
    json={
        "query": "Show me active floats in the Indian Ocean",
        "max_results": 10
    }
)
print(response.json())
```

### JavaScript
```javascript
// Get float locations
fetch('http://localhost:8000/api/visualize/map/floats')
  .then(response => response.json())
  .then(data => console.log(data));
```

### cURL
```bash
# Upload NetCDF file
curl -X POST http://localhost:8000/api/ingest/upload \
  -F "file=@float_data.nc"
```

---

## Interactive Documentation

Visit `http://localhost:8000/docs` for interactive Swagger UI documentation with:
- Try-it-out functionality
- Request/response examples
- Schema definitions
- Authentication testing

---

**Last Updated**: December 2025  
**API Version**: 1.0.0
