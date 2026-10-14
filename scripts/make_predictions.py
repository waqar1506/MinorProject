import sys
import os
from datetime import datetime

backend_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend')
sys.path.insert(0, backend_path)

from sqlalchemy.orm import Session
from app.services.database import SessionLocal, Base
from app.models.zone import Zone
from app.models.rainfall import RainfallData
from app.models.drainage import DrainageData
from app.models.prediction import Prediction
from ml.predictor import predictor

def make_predictions():
    db = SessionLocal()
    try:
        zones = db.query(Zone).all()
        for zone in zones:
            # get recent rainfall for this zone
            rainfall = db.query(RainfallData).filter(
                RainfallData.zone_id == zone.zone_id
            ).order_by(RainfallData.timestamp.desc()).first()
            # get avg drainage stress
            drainages = db.query(DrainageData).filter(
                DrainageData.zone_id == zone.zone_id
            ).all()
            drainage_stress = 0
            if drainages:
                total_capacity = sum(d.capacity_lps for d in drainages)
                total_flow = sum(d.current_flow_lps for d in drainages)
                if total_capacity > 0:
                    drainage_stress = min(total_flow / total_capacity, 1.0)
            features = {
                "rainfall_mm": rainfall.accumulated_mm if rainfall else 0,
                "drainage_stress": drainage_stress,
                "elevation": zone.elevation_avg or 200,
                "slope": zone.slope_avg or 2.0,
                "imperviousness": 0.7 if zone.land_use_type == "commercial" else 0.5 if zone.land_use_type == "residential" else 0.6,
                "historical_floods": 2 if zone.elevation_avg and zone.elevation_avg < 210 else 1
            }
            result = predictor.predict(features)
            pred = Prediction(
                zone_id=zone.zone_id,
                timestamp=datetime.now(),
                probability=result["probability"],
                severity=result["severity"],
                confidence=result["confidence"],
                model_used=result["model_used"]
            )
            db.add(pred)
        db.commit()
        print(f"Predictions created for {len(zones)} zones")
    except Exception as e:
        print("Error:", e)
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    make_predictions()
