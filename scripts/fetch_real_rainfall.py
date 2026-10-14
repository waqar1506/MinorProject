import sys
import os
import requests
from datetime import datetime, timedelta

backend_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend')
sys.path.insert(0, backend_path)

from app.services.database import SessionLocal
from app.models.zone import Zone
from app.models.rainfall import RainfallData

def fetch_rainfall(lat, lon):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "precipitation,rain",
        "past_hours": 24,
        "forecast_hours": 1,
        "timezone": "Asia/Kolkata"
    }
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    return resp.json()

def main():
    db = SessionLocal()
    zones = db.query(Zone).all()
    print(f"Fetching real rainfall for {len(zones)} zones...")

    success = 0
    for zone in zones:
        try:
            data = fetch_rainfall(zone.latitude, zone.longitude)
            hours = data.get("hourly", {})
            times = hours.get("time", [])
            precip = hours.get("precipitation", [])

            for t, p in zip(times, precip):
                if p is None:
                    continue
                ts = datetime.fromisoformat(t)
                record = RainfallData(
                    zone_id=zone.zone_id,
                    station_id=f"OPEN-METEO-{zone.zone_id[:8]}",
                    timestamp=ts,
                    intensity_mmhr=float(p),
                    accumulated_mm=float(p),
                    duration_min=60,
                    source="open-meteo"
                )
                db.add(record)
            success += 1
        except Exception as e:
            print(f"  Error {zone.zone_name}: {e}")

    db.commit()
    db.close()
    print(f"Done. Fetched rainfall for {success}/{len(zones)} zones")

if __name__ == "__main__":
    main()
