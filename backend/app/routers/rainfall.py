from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.services.database import get_db
from app.models.rainfall import RainfallData

router = APIRouter(prefix="/api/rainfall", tags=["rainfall"])

@router.get("/")
def get_rainfall(zone_id: str = None, db: Session = Depends(get_db)):
    query = db.query(RainfallData)
    if zone_id:
        query = query.filter(RainfallData.zone_id == zone_id)
    return query.order_by(RainfallData.timestamp.desc()).limit(100).all()
