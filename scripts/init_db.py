import json
import sys
import os
from datetime import datetime

backend_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend')
sys.path.insert(0, backend_path)

from app.services.database import engine, Base, SessionLocal
from app.models.zone import Zone
from app.models.rainfall import RainfallData
from app.models.drainage import DrainageData

def init_database():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Tables created!")

def load_data():
    db = SessionLocal()
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    try:
        # Load zones
        zones_file = os.path.join(base_dir, 'data/delhi_zones.json')
        if os.path.exists(zones_file):
            print("Loading zones...")
            with open(zones_file, 'r') as f:
                zones = json.load(f)
            for z in zones:
                z.pop('geometry_json', None)
                db.add(Zone(**z))
            db.commit()
            print(f"  -> {len(zones)} zones loaded")
        
        # Load drainage
        drainage_file = os.path.join(base_dir, 'data/delhi_drainage.json')
        if os.path.exists(drainage_file):
            print("Loading drainage...")
            with open(drainage_file, 'r') as f:
                drainage = json.load(f)
            for d in drainage:
                db.add(DrainageData(**d))
            db.commit()
            print(f"  -> {len(drainage)} drainage records loaded")
        
        # Load rainfall
        rainfall_file = os.path.join(base_dir, 'data/delhi_rainfall.json')
        if os.path.exists(rainfall_file):
            print("Loading rainfall...")
            with open(rainfall_file, 'r') as f:
                rainfall = json.load(f)
            for r in rainfall:
                r['timestamp'] = datetime.fromisoformat(r['timestamp'])
                db.add(RainfallData(**r))
            db.commit()
            print(f"  -> {len(rainfall)} rainfall records loaded")
        
        print("Database initialized!")
        
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_database()
    load_data()
