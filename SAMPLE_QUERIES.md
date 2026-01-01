# Quick Reference: Sample Queries for FloatChat

## 🔍 Natural Language Queries

Try these queries in the FloatChat frontend (http://localhost:8501):

### Basic Float Queries
```
Show me all active ARGO floats
List floats in the Indian Ocean
How many BGC floats are there?
Show me floats deployed in 2024
Which floats are in the Arabian Sea?
```

### Location-Based Queries
```
Find floats near the equator
Show me floats in the Southern Ocean
List all floats in the Mediterranean Sea
Which floats are in the Bay of Bengal?
Show floats between 10°N and 20°N
```

### Temperature Queries
```
What's the average surface temperature?
Show temperature profiles in the Arctic Ocean
Find floats with temperature below 5°C
What's the temperature at 1000m depth?
Compare temperatures across different regions
```

### Salinity Queries
```
Show salinity profiles in the Mediterranean
What's the average salinity in the Indian Ocean?
Find areas with high salinity
Show salinity variation with depth
```

### BGC Queries (for BGC-enabled floats)
```
Show me all BGC floats
What's the oxygen level at 500m?
List floats measuring chlorophyll
Show pH values in the Southern Ocean
Find floats with nitrate data
```

### Temporal Queries
```
Show recent measurements from last month
List floats deployed in 2023
What's the trend in temperature over time?
Show profiles from the last 6 months
```

### Advanced Queries
```
Compare temperature between Atlantic and Pacific
Show floats with more than 20 profiles
Which region has the most active floats?
Find anomalies in temperature data
Show correlation between temperature and salinity
```

## 💾 SQL Queries for Database Viewer

Use these in the Database Viewer (http://localhost:8502):

### Count Statistics
```sql
-- Total number of floats
SELECT COUNT(*) as total_floats FROM argo_floats;

-- Active floats
SELECT COUNT(*) as active_floats FROM argo_floats WHERE status = 'active';

-- BGC floats
SELECT COUNT(*) as bgc_floats FROM argo_floats WHERE has_bgc = 1;

-- Total profiles
SELECT COUNT(*) as total_profiles FROM argo_profiles;
```

### Float Information
```sql
-- List all floats with their status
SELECT float_id, status, latitude, longitude, program, project 
FROM argo_floats 
ORDER BY float_id;

-- Floats by region (from metadata)
SELECT region, COUNT(DISTINCT float_id) as float_count 
FROM dataset_metadata 
GROUP BY region 
ORDER BY float_count DESC;

-- BGC floats only
SELECT float_id, latitude, longitude, program, deployment_date 
FROM argo_floats 
WHERE has_bgc = 1;
```

### Profile Queries
```sql
-- Recent profiles
SELECT profile_id, float_id, measurement_date, latitude, longitude 
FROM argo_profiles 
ORDER BY measurement_date DESC 
LIMIT 20;

-- Profiles by float
SELECT float_id, COUNT(*) as profile_count 
FROM argo_profiles 
GROUP BY float_id 
ORDER BY profile_count DESC;

-- Profiles in a specific region (Indian Ocean example)
SELECT p.profile_id, p.measurement_date, p.latitude, p.longitude 
FROM argo_profiles p 
WHERE p.latitude BETWEEN -40 AND 20 
  AND p.longitude BETWEEN 40 AND 120 
ORDER BY p.measurement_date DESC;
```

### Temperature Analysis
```sql
-- Average temperature statistics
SELECT 
    region,
    ROUND(AVG(temp_mean), 2) as avg_temp,
    ROUND(MIN(temp_min), 2) as min_temp,
    ROUND(MAX(temp_max), 2) as max_temp
FROM dataset_metadata 
GROUP BY region 
ORDER BY avg_temp DESC;

-- Temperature by depth (requires JSON parsing)
SELECT profile_id, measurement_date 
FROM argo_profiles 
WHERE json_extract(measurements, '$.temperature[0]') > 25;
```

### Salinity Analysis
```sql
-- Average salinity by region
SELECT 
    region,
    ROUND(AVG(sal_mean), 2) as avg_salinity,
    ROUND(MIN(sal_min), 2) as min_salinity,
    ROUND(MAX(sal_max), 2) as max_salinity
FROM dataset_metadata 
GROUP BY region 
ORDER BY avg_salinity DESC;
```

### Temporal Analysis
```sql
-- Floats deployed by year
SELECT 
    strftime('%Y', deployment_date) as year,
    COUNT(*) as floats_deployed
FROM argo_floats 
GROUP BY year 
ORDER BY year;

-- Profiles by month
SELECT 
    strftime('%Y-%m', measurement_date) as month,
    COUNT(*) as profile_count
FROM argo_profiles 
GROUP BY month 
ORDER BY month DESC 
LIMIT 12;
```

### Geographic Distribution
```sql
-- Floats by latitude bands
SELECT 
    CASE 
        WHEN latitude >= 60 THEN 'High North (>60°N)'
        WHEN latitude >= 30 THEN 'Mid North (30-60°N)'
        WHEN latitude >= 0 THEN 'Tropical North (0-30°N)'
        WHEN latitude >= -30 THEN 'Tropical South (0-30°S)'
        WHEN latitude >= -60 THEN 'Mid South (30-60°S)'
        ELSE 'High South (<60°S)'
    END as latitude_band,
    COUNT(*) as float_count
FROM argo_floats 
GROUP BY latitude_band 
ORDER BY 
    CASE latitude_band
        WHEN 'High North (>60°N)' THEN 1
        WHEN 'Mid North (30-60°N)' THEN 2
        WHEN 'Tropical North (0-30°N)' THEN 3
        WHEN 'Tropical South (0-30°S)' THEN 4
        WHEN 'Mid South (30-60°S)' THEN 5
        WHEN 'High South (<60°S)' THEN 6
    END;
```

### Program and Project Statistics
```sql
-- Floats by program
SELECT program, COUNT(*) as float_count 
FROM argo_floats 
GROUP BY program 
ORDER BY float_count DESC;

-- Floats by project
SELECT project, COUNT(*) as float_count 
FROM argo_floats 
GROUP BY project 
ORDER BY float_count DESC;

-- Floats by data center
SELECT data_center, COUNT(*) as float_count 
FROM argo_floats 
GROUP BY data_center 
ORDER BY float_count DESC;
```

### Data Quality
```sql
-- Profiles by data mode
SELECT 
    data_mode,
    CASE 
        WHEN data_mode = 'R' THEN 'Real-time'
        WHEN data_mode = 'D' THEN 'Delayed'
        WHEN data_mode = 'A' THEN 'Adjusted'
        ELSE 'Unknown'
    END as mode_description,
    COUNT(*) as profile_count
FROM argo_profiles 
GROUP BY data_mode;

-- Position quality control
SELECT 
    position_qc,
    COUNT(*) as profile_count
FROM argo_profiles 
GROUP BY position_qc 
ORDER BY position_qc;
```

### Export Queries
```sql
-- Export float summary
SELECT 
    f.float_id,
    f.status,
    f.latitude,
    f.longitude,
    f.program,
    f.project,
    f.deployment_date,
    COUNT(p.id) as total_profiles
FROM argo_floats f 
LEFT JOIN argo_profiles p ON f.id = p.float_id 
GROUP BY f.id 
ORDER BY f.float_id;

-- Export profile data for a specific float
SELECT 
    profile_id,
    cycle_number,
    measurement_date,
    latitude,
    longitude,
    data_mode
FROM argo_profiles 
WHERE float_id = (SELECT id FROM argo_floats WHERE float_id = '2900000')
ORDER BY cycle_number;
```

## 🎨 Visualization Ideas

### Maps
- Plot all float locations on a world map
- Show float density by region
- Animate float drift over time
- Color-code by temperature or salinity

### Time Series
- Temperature trends over time
- Salinity variations
- Float deployment timeline
- Profile frequency analysis

### Depth Profiles
- Temperature vs depth
- Salinity vs depth
- Oxygen vs depth (BGC floats)
- Multi-parameter comparison

### Statistical Charts
- Histogram of surface temperatures
- Box plots by region
- Scatter plots (temp vs salinity)
- Correlation matrices

## 📊 Dashboard Metrics

Key metrics to display:
- **Total Floats**: 250
- **Active Floats**: 172
- **Total Profiles**: 5,394
- **BGC Floats**: 72
- **Ocean Regions**: 10
- **Latest Update**: Last 30 days
- **Data Coverage**: 2022-2025

---

**💡 Tip**: Start with simple queries and gradually build more complex ones!
