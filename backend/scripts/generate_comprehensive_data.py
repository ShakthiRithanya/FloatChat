"""
Generate comprehensive ARGO float data for FloatChat
This script creates realistic dummy data for worldwide ARGO floats
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.database import SessionLocal, engine, Base
from models.argo import ArgoFloat, ArgoProfile, DatasetMetadata
from datetime import datetime, timedelta
import random
import json

# Ocean regions with realistic coordinates
OCEAN_REGIONS = {
    "North Atlantic": {"lat_range": (30, 60), "lon_range": (-60, -10), "temp_base": 15},
    "South Atlantic": {"lat_range": (-50, -10), "lon_range": (-40, 20), "temp_base": 18},
    "North Pacific": {"lat_range": (20, 50), "lon_range": (140, -120), "temp_base": 16},
    "South Pacific": {"lat_range": (-50, -10), "lon_range": (140, -80), "temp_base": 17},
    "Indian Ocean": {"lat_range": (-40, 20), "lon_range": (40, 120), "temp_base": 22},
    "Southern Ocean": {"lat_range": (-70, -40), "lon_range": (-180, 180), "temp_base": 2},
    "Arctic Ocean": {"lat_range": (70, 85), "lon_range": (-180, 180), "temp_base": -1},
    "Mediterranean Sea": {"lat_range": (30, 45), "lon_range": (0, 40), "temp_base": 20},
    "Bay of Bengal": {"lat_range": (5, 22), "lon_range": (80, 95), "temp_base": 28},
    "Arabian Sea": {"lat_range": (5, 25), "lon_range": (50, 75), "temp_base": 26},
}

# ARGO programs worldwide
PROGRAMS = [
    "ARGO-INDIA", "ARGO-USA", "ARGO-FRANCE", "ARGO-JAPAN", "ARGO-CHINA",
    "ARGO-UK", "ARGO-AUSTRALIA", "ARGO-GERMANY", "ARGO-CANADA", "ARGO-BRAZIL",
    "EURO-ARGO", "SOCCOM", "BGC-ARGO", "DEEP-ARGO"
]

# Data centers
DATA_CENTERS = [
    "INCOIS", "AOML", "CORIOLIS", "JAMSTEC", "CSIRO", 
    "BODC", "MEDS", "KMA", "KORDI", "NMDIS"
]

# Project types
PROJECTS = [
    "Indian Ocean Observation", "Atlantic Meridional Overturning",
    "Pacific Climate Monitoring", "Southern Ocean Carbon",
    "Arctic Climate Change", "Equatorial Studies",
    "Deep Ocean Circulation", "BGC Monitoring",
    "Coastal Upwelling", "Monsoon Dynamics"
]

def generate_float_id(index):
    """Generate realistic ARGO float ID"""
    return f"{2900000 + index}"

def generate_realistic_profile(float_obj, cycle, region_info):
    """Generate realistic oceanographic profile"""
    
    # Depth levels (standard ARGO)
    depths = [0, 5, 10, 20, 30, 50, 75, 100, 125, 150, 200, 250, 300, 400, 500, 
              600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 
              1800, 1900, 2000]
    
    # Temperature profile (decreases with depth)
    temp_base = region_info["temp_base"]
    temperatures = []
    for depth in depths:
        # Realistic temperature decay with depth
        if depth < 100:
            temp = temp_base - (depth * 0.05) + random.uniform(-1, 1)
        elif depth < 500:
            temp = temp_base - 5 - ((depth - 100) * 0.01) + random.uniform(-0.5, 0.5)
        else:
            temp = temp_base - 9 - ((depth - 500) * 0.002) + random.uniform(-0.3, 0.3)
        temperatures.append(max(temp, -2))  # Ocean water doesn't freeze below -2°C
    
    # Salinity profile (varies by region)
    sal_base = 35.0
    if "Mediterranean" in float_obj.project:
        sal_base = 38.0
    elif "Arctic" in float_obj.project:
        sal_base = 32.0
    
    salinities = []
    for depth in depths:
        sal = sal_base + random.uniform(-0.5, 0.5)
        if depth > 1000:
            sal += 0.2  # Slightly higher salinity in deep water
        salinities.append(sal)
    
    measurements = {
        "depth": depths,
        "temperature": temperatures,
        "salinity": salinities,
        "pressure": [d * 1.02 for d in depths]  # Approximate pressure in dbar
    }
    
    # BGC data for BGC floats
    bgc_data = None
    if float_obj.has_bgc:
        oxygen = []
        chlorophyll = []
        ph = []
        nitrate = []
        
        for depth in depths:
            # Oxygen decreases with depth
            o2 = 250 - (depth * 0.08) + random.uniform(-10, 10)
            oxygen.append(max(o2, 50))
            
            # Chlorophyll high near surface
            if depth < 100:
                chl = 0.8 - (depth * 0.007) + random.uniform(-0.1, 0.1)
            else:
                chl = 0.05 + random.uniform(-0.02, 0.02)
            chlorophyll.append(max(chl, 0))
            
            # pH slightly decreases with depth
            ph_val = 8.1 - (depth * 0.0001) + random.uniform(-0.05, 0.05)
            ph.append(ph_val)
            
            # Nitrate increases with depth
            no3 = (depth * 0.01) + random.uniform(-1, 1)
            nitrate.append(max(no3, 0))
        
        bgc_data = {
            "oxygen": oxygen,
            "chlorophyll": chlorophyll,
            "ph": ph,
            "nitrate": nitrate
        }
    
    return measurements, bgc_data

def seed_comprehensive_data(num_floats=200, profiles_per_float=20):
    """
    Seed database with comprehensive ARGO data
    
    Args:
        num_floats: Number of floats to create (default: 200)
        profiles_per_float: Number of profiles per float (default: 20)
    """
    
    print(f"🌊 Generating {num_floats} ARGO floats with {profiles_per_float} profiles each...")
    print(f"📊 Total profiles to create: {num_floats * profiles_per_float}")
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Clear existing data
        print("🗑️  Clearing existing data...")
        db.query(DatasetMetadata).delete()
        db.query(ArgoProfile).delete()
        db.query(ArgoFloat).delete()
        db.commit()
        
        float_objects = []
        total_profiles = 0
        total_metadata = 0
        
        # Generate floats
        print(f"\n🚀 Creating {num_floats} floats...")
        for i in range(num_floats):
            # Select random region
            region_name = random.choice(list(OCEAN_REGIONS.keys()))
            region_info = OCEAN_REGIONS[region_name]
            
            # Generate location within region
            lat = random.uniform(region_info["lat_range"][0], region_info["lat_range"][1])
            lon = random.uniform(region_info["lon_range"][0], region_info["lon_range"][1])
            
            # Determine float capabilities
            has_bgc = random.random() < 0.3  # 30% BGC floats
            
            # Random deployment date (last 3 years)
            days_ago = random.randint(0, 1095)
            deployment_date = datetime.utcnow() - timedelta(days=days_ago)
            
            # Status based on age
            if days_ago < 365:
                status = "active"
            elif days_ago < 730:
                status = "active" if random.random() < 0.8 else "inactive"
            else:
                status = random.choice(["active", "inactive", "dead"])
            
            float_id = generate_float_id(i)
            
            float_obj = ArgoFloat(
                float_id=float_id,
                platform_number=float_id,
                wmo_id=float_id,
                status=status,
                latitude=lat,
                longitude=lon,
                program=random.choice(PROGRAMS),
                project=random.choice(PROJECTS),
                data_center=random.choice(DATA_CENTERS),
                has_temperature=1,
                has_salinity=1,
                has_bgc=1 if has_bgc else 0,
                deployment_date=deployment_date,
                last_update=datetime.utcnow() - timedelta(days=random.randint(0, 30))
            )
            
            db.add(float_obj)
            float_objects.append((float_obj, region_name, region_info))
            
            if (i + 1) % 50 == 0:
                print(f"  ✓ Created {i + 1}/{num_floats} floats...")
        
        db.commit()
        print(f"✅ Created {len(float_objects)} floats\n")
        
        # Generate profiles for each float
        print(f"📈 Creating profiles...")
        for idx, (float_obj, region_name, region_info) in enumerate(float_objects):
            # Number of profiles based on float age and status
            if float_obj.status == "dead":
                num_profiles = random.randint(5, 15)
            elif float_obj.status == "inactive":
                num_profiles = random.randint(10, profiles_per_float - 5)
            else:
                num_profiles = profiles_per_float
            
            for cycle in range(num_profiles):
                # Profile date (every 10 days)
                measurement_date = float_obj.deployment_date + timedelta(days=10 * cycle)
                
                # Float drifts over time
                lat_drift = random.uniform(-0.5, 0.5) * cycle
                lon_drift = random.uniform(-0.5, 0.5) * cycle
                profile_lat = float_obj.latitude + lat_drift
                profile_lon = float_obj.longitude + lon_drift
                
                # Generate realistic measurements
                measurements, bgc_data = generate_realistic_profile(float_obj, cycle, region_info)
                
                profile_id = f"{float_obj.float_id}_cycle_{cycle:04d}"
                
                profile = ArgoProfile(
                    profile_id=profile_id,
                    float_id=float_obj.id,
                    cycle_number=cycle,
                    measurement_date=measurement_date,
                    latitude=profile_lat,
                    longitude=profile_lon,
                    measurements=measurements,
                    bgc_data=bgc_data,
                    data_mode=random.choice(["R", "D", "A"]),
                    position_qc=random.choice([1, 1, 1, 2, 8]),  # Mostly good quality
                    netcdf_file=f"argo_{float_obj.float_id}_{cycle:04d}.nc"
                )
                
                db.add(profile)
                
                # Create metadata for semantic search
                params = ["temperature", "salinity", "pressure"]
                if bgc_data:
                    params.extend(["oxygen", "chlorophyll", "ph", "nitrate"])
                
                description = (
                    f"ARGO float {float_obj.float_id} profile {cycle} in {region_name} "
                    f"at {profile_lat:.2f}°N, {profile_lon:.2f}°E on {measurement_date.strftime('%Y-%m-%d')}. "
                    f"Measuring {', '.join(params)}. "
                    f"Program: {float_obj.program}, Project: {float_obj.project}. "
                    f"Temperature range: {min(measurements['temperature']):.1f}°C to {max(measurements['temperature']):.1f}°C, "
                    f"Salinity range: {min(measurements['salinity']):.1f} to {max(measurements['salinity']):.1f} PSU."
                )
                
                metadata = DatasetMetadata(
                    float_id=float_obj.float_id,
                    profile_id=profile_id,
                    description=description,
                    region=region_name,
                    time_period=measurement_date.strftime("%Y-%m"),
                    parameters=",".join(params),
                    embedding_id=f"emb_{profile_id}",
                    temp_min=min(measurements['temperature']),
                    temp_max=max(measurements['temperature']),
                    temp_mean=sum(measurements['temperature']) / len(measurements['temperature']),
                    sal_min=min(measurements['salinity']),
                    sal_max=max(measurements['salinity']),
                    sal_mean=sum(measurements['salinity']) / len(measurements['salinity']),
                    depth_min=min(measurements['depth']),
                    depth_max=max(measurements['depth'])
                )
                
                db.add(metadata)
                total_profiles += 1
                total_metadata += 1
            
            if (idx + 1) % 20 == 0:
                db.commit()
                print(f"  ✓ Processed {idx + 1}/{len(float_objects)} floats ({total_profiles} profiles)...")
        
        db.commit()
        
        # Print summary
        print(f"\n{'='*60}")
        print(f"🎉 Database seeding complete!")
        print(f"{'='*60}")
        print(f"📊 Summary:")
        print(f"  • Total Floats: {len(float_objects)}")
        print(f"  • Total Profiles: {total_profiles}")
        print(f"  • Total Metadata Records: {total_metadata}")
        print(f"  • Active Floats: {sum(1 for f, _, _ in float_objects if f.status == 'active')}")
        print(f"  • BGC Floats: {sum(1 for f, _, _ in float_objects if f.has_bgc)}")
        print(f"  • Ocean Regions Covered: {len(OCEAN_REGIONS)}")
        print(f"{'='*60}")
        
        # Region breakdown
        print(f"\n📍 Floats by Region:")
        region_counts = {}
        for _, region_name, _ in float_objects:
            region_counts[region_name] = region_counts.get(region_name, 0) + 1
        
        for region, count in sorted(region_counts.items(), key=lambda x: x[1], reverse=True):
            print(f"  • {region}: {count} floats")
        
        print(f"\n✅ All data successfully loaded!")
        print(f"🌐 Access the Database Viewer at: http://localhost:8502")
        print(f"🎨 Access the Frontend at: http://localhost:8501")
        
    except Exception as e:
        print(f"\n❌ Error seeding database: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    
    finally:
        db.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Seed ARGO float database')
    parser.add_argument('--floats', type=int, default=200, help='Number of floats to create (default: 200)')
    parser.add_argument('--profiles', type=int, default=20, help='Profiles per float (default: 20)')
    
    args = parser.parse_args()
    
    seed_comprehensive_data(num_floats=args.floats, profiles_per_float=args.profiles)
