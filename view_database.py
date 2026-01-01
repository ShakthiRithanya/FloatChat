"""
Database viewer - view SQLAlchemy models and data
"""
import sys
sys.path.insert(0, 'c:\\Users\\5530\\OneDrive\\Desktop\\Float chat\\backend')

from core.database import SessionLocal
from models.argo import ArgoFloat, ArgoProfile, QueryLog

def view_floats():
    """View ARGO floats"""
    db = SessionLocal()
    try:
        floats = db.query(ArgoFloat).limit(10).all()
        print("\n📊 ARGO FLOATS:")
        print("=" * 80)
        if floats:
            for float_obj in floats:
                print(f"ID: {float_obj.float_id} | Lat: {float_obj.latitude} | Lon: {float_obj.longitude} | Status: {float_obj.status}")
        else:
            print("No floats found in database")
    except Exception as e:
        print(f"Error querying floats: {e}")
    finally:
        db.close()

def view_profiles():
    """View ARGO profiles"""
    db = SessionLocal()
    try:
        profiles = db.query(ArgoProfile).limit(10).all()
        print("\n📈 ARGO PROFILES:")
        print("=" * 80)
        if profiles:
            for profile in profiles:
                print(f"Profile ID: {profile.profile_id} | Float: {profile.float_id} | Date: {profile.measurement_date}")
        else:
            print("No profiles found in database")
    except Exception as e:
        print(f"Error querying profiles: {e}")
    finally:
        db.close()

def view_query_logs():
    """View query logs"""
    db = SessionLocal()
    try:
        logs = db.query(QueryLog).order_by(QueryLog.timestamp.desc()).limit(10).all()
        print("\n📝 RECENT QUERIES:")
        print("=" * 80)
        if logs:
            for log in logs:
                print(f"[{log.timestamp}] Query: {log.query_text[:50]}... | Success: {log.success == 1}")
        else:
            print("No query logs found")
    except Exception as e:
        print(f"Error querying logs: {e}")
    finally:
        db.close()

def view_database_stats():
    """View database statistics"""
    db = SessionLocal()
    try:
        float_count = db.query(ArgoFloat).count()
        profile_count = db.query(ArgoProfile).count()
        query_count = db.query(QueryLog).count()
        
        print("\n📊 DATABASE STATISTICS:")
        print("=" * 80)
        print(f"Total ARGO Floats: {float_count}")
        print(f"Total Profiles: {profile_count}")
        print(f"Total Queries Logged: {query_count}")
    except Exception as e:
        print(f"Error getting stats: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("\n🗄️  FloatChat Database Viewer")
    print("=" * 80)
    
    view_database_stats()
    view_floats()
    view_profiles()
    view_query_logs()
    
    print("\n" + "=" * 80)
