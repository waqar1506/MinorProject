import json
import urllib.parse
import urllib.request
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.services.database import get_db
from app.services.auth import get_current_user
from app.models.user import User
from app.models.zone import Zone
from app.models.rainfall import RainfallData

router = APIRouter(prefix="/api/rainfall", tags=["rainfall"])

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"


@router.get("/")
def get_rainfall(zone_id: str = None, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    query = db.query(RainfallData)
    if zone_id:
        query = query.filter(RainfallData.zone_id == zone_id)
    return query.order_by(RainfallData.timestamp.desc()).limit(100).all()


def fetch_open_meteo(latitude: float, longitude: float) -> dict:
    """Fetch the last 24 hours (plus 1 forecast hour) of hourly rainfall for a point."""
    params = urllib.parse.urlencode({
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "precipitation,rain",
        "past_hours": 24,
        "forecast_hours": 1,
        "timezone": "Asia/Kolkata",
    })
    request = urllib.request.Request(f"{OPEN_METEO_URL}?{params}", headers={"User-Agent": "urban-flood-nowcast"})
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.loads(response.read().decode("utf-8"))


@router.post("/refresh/{zone_id}")
def refresh_rainfall(zone_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Pull the latest hourly rainfall for one zone from Open-Meteo and store new records."""
    zone = db.query(Zone).filter(Zone.zone_id == zone_id).first()
    if zone is None:
        raise HTTPException(status_code=404, detail="Zone not found")

    try:
        payload = fetch_open_meteo(zone.latitude, zone.longitude)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Could not reach Open-Meteo: {exc}")

    hourly = payload.get("hourly", {})
    times = hourly.get("time", [])
    precipitation = hourly.get("precipitation", [])
    if not times:
        raise HTTPException(status_code=502, detail="Open-Meteo returned no hourly rainfall data")

    existing = {
        timestamp
        for (timestamp,) in db.query(RainfallData.timestamp).filter(
            RainfallData.zone_id == zone.zone_id,
            RainfallData.source == "open-meteo",
        )
    }

    inserted = 0
    for raw_time, value in zip(times, precipitation):
        if value is None:
            continue
        timestamp = datetime.fromisoformat(raw_time)
        if timestamp in existing:
            continue
        db.add(RainfallData(
            zone_id=zone.zone_id,
            station_id=f"OPEN-METEO-{zone.zone_id[:8]}",
            timestamp=timestamp,
            intensity_mmhr=float(value),
            accumulated_mm=float(value),
            duration_min=60,
            source="open-meteo",
        ))
        inserted += 1

    db.commit()
    return {"zone_id": zone.zone_id, "inserted": inserted, "source": "open-meteo"}
