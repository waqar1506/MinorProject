from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.services.database import get_db
from app.services.auth import get_current_user
from app.models.user import User
from app.models.drainage import DrainageData

router = APIRouter(prefix="/api/drainage", tags=["drainage"])

@router.get("/")
def get_drainage(zone_id: str = None, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    query = db.query(DrainageData)
    if zone_id:
        query = query.filter(DrainageData.zone_id == zone_id)
    return query.all()
