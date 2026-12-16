from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.services.database import get_db
from app.services.auth import get_current_user
from app.models.user import User
from app.models.rainfall import RainfallData

router = APIRouter(prefix="/api/rainfall", tags=["rainfall"])

@router.get("/")
def get_rainfall(zone_id: str = None, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    query = db.query(RainfallData)
    if zone_id:
        query = query.filter(RainfallData.zone_id == zone_id)
    return query.order_by(RainfallData.timestamp.desc()).limit(100).all()
