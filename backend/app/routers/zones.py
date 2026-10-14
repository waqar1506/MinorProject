from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.services.database import get_db
from app.models.zone import Zone
from app.schemas.zone import ZoneResponse

router = APIRouter(prefix="/api/zones", tags=["zones"])

@router.get("/", response_model=list[ZoneResponse])
def get_zones(db: Session = Depends(get_db)):
    return db.query(Zone).all()

@router.get("/{zone_id}", response_model=ZoneResponse)
def get_zone(zone_id: str, db: Session = Depends(get_db)):
    return db.query(Zone).filter(Zone.zone_id == zone_id).first()
