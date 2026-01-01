"""
Seed database with sample data for testing
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.database import SessionLocal, engine, Base
from models.argo import ArgoFloat, ArgoProfile, DatasetMetadata
from datetime import datetime, timedelta
import random

def seed_database():
    """Seed database with sample ARGO data"""
    
    print("🌱 Seeding database with sample data...")
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Check if data already exists
        existing_floats = db.query(ArgoFloat).count()
        if existing_floats > 0:
            print(f"⚠️  Database already has {existing_floats} floats. Skipping seed.")
            return
        
        # Create sample floats
        sample_floats = [
            {
                "float_id": "2903321",
                "platform_number": "2903321",
                "wmo_id": "2903321",
                "status": "active",
                "latitude": 10.5,
                "longitude": 75.0,
                "program": "ARGO-INDIA",
                "project": "Indian Ocean Observation",
                "data_center": "INCOIS",
                "has_temperature": 1,
                "has_salinity": 1,
                "has_bgc": 1,
                "deployment_date": datetime(2023, 1, 15),
                "last_update": datetime.utcnow()
            },
            {
                "float_id": "2903322",
                "platform_number": "2903322",
                "wmo_id": "2903322",
                "status": "active",
                "latitude": 5.0,
                "longitude": 80.0,
                "program": "ARGO-INDIA",
                "project": "Indian Ocean Observation",
                "data_center": "INCOIS",
                "has_temperature": 1,
                "has_salinity": 1,
                "has_bgc": 0,
                "deployment_date": datetime(2023, 3, 20),
                "last_update": datetime.utcnow()
            },
            {
                "float_id": "2903323",
                "platform_number": "2903323",
                "wmo_id": "2903323",
                "status": "active",
                "latitude": 0.0,
                "longitude": 70.0,
                "program": "ARGO-INDIA",
                "project": "Equatorial Studies",
                "data_center": "INCOIS",
                "has_temperature": 1,
                "has_salinity": 1,
                "has_bgc": 1,
                "deployment_date": datetime(2023, 6, 10),
                "last_update": datetime.utcnow()
            }
        ]
        
        float_objects = []
        for float_data in sample_floats:
            float_obj = ArgoFloat(**float_data)
            db.add(float_obj)
            float_objects.append(float_obj)
        
        db.commit()
        print(f"✅ Created {len(float_objects)} sample floats")
        
        # Create sample profiles for each float
        total_profiles = 0
        for float_obj in float_objects:
            # Create 5 profiles per float
            for i in range(5):
                # Generate sample measurements
                depths = list(range(0, 2000, 50))  # 0 to 2000m in 50m increments
                temperatures = [25 - (d * 0.01) + random.uniform(-0.5, 0.5) for d in depths]
                salinities = [35 + random.uniform(-0.5, 0.5) for _ in depths]
                
                measurements = {
                    "depth": depths,
                    "temperature": temperatures,
                    "salinity": salinities
                }
                
                # BGC data for BGC floats
                bgc_data = None
                if float_obj.has_bgc:
                    bgc_data = {
                        "oxygen": [200 - (d * 0.05) + random.uniform(-5, 5) for d in depths],
                        "chlorophyll": [0.5 - (d * 0.0001) + random.uniform(-0.1, 0.1) for d in depths]
                    }
                
                # Create profile
                measurement_date = float_obj.deployment_date + timedelta(days=10 * i)
                
                profile = ArgoProfile(
                    profile_id=f"{float_obj.float_id}_cycle_{i}",
                    float_id=float_obj.id,
                    cycle_number=i,
                    measurement_date=measurement_date,
                    latitude=float_obj.latitude + random.uniform(-2, 2),
                    longitude=float_obj.longitude + random.uniform(-2, 2),
                    measurements=measurements,
                    bgc_data=bgc_data,
                    data_mode="R",
                    netcdf_file=f"sample_{float_obj.float_id}_cycle_{i}.nc"
                )
                
                db.add(profile)
                
                # Create metadata
                params = ["temperature", "salinity"]
                if bgc_data:
                    params.extend(["oxygen", "chlorophyll"])
                
                metadata = DatasetMetadata(
                    float_id=float_obj.float_id,
                    profile_id=profile.profile_id,
                    description=f"ARGO float {float_obj.float_id} profile at {profile.latitude:.2f}°N, {profile.longitude:.2f}°E measuring {', '.join(params)}",
                    region="Indian Ocean",
                    time_period=measurement_date.strftime("%Y-%m"),
                    parameters=",".join(params),
                    embedding_id=f"emb_{profile.profile_id}",
                    temp_min=min(temperatures),
                    temp_max=max(temperatures),
                    temp_mean=sum(temperatures) / len(temperatures),
                    sal_min=min(salinities),
                    sal_max=max(salinities),
                    sal_mean=sum(salinities) / len(salinities),
                    depth_min=min(depths),
                    depth_max=max(depths)
                )
                
                db.add(metadata)
                total_profiles += 1
        
        db.commit()
        print(f"✅ Created {total_profiles} sample profiles")
        
        print("🎉 Database seeding complete!")
        
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        db.rollback()
    
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
