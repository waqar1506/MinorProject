from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.services.database import get_db
from app.models.drainage import DrainageData

router = APIRouter(prefix="/api/drainage", tags=["drainage"])

@router.get("/")
def get_drainage(zone_id: str = None, db: Session = Depends(get_db)):
    query = db.query(DrainageData)
    if zone_id:
        query = query.filter(DrainageData.zone_id == zone_id)
    return query.all()
