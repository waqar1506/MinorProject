from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.services.database import get_db
from app.models.prediction import Prediction
from app.schemas.prediction import PredictionResponse

router = APIRouter(prefix="/api/predictions", tags=["predictions"])

@router.get("/", response_model=list[PredictionResponse])
def get_predictions(db: Session = Depends(get_db)):
    return db.query(Prediction).order_by(Prediction.created_at.desc()).limit(100).all()

@router.get("/{zone_id}", response_model=list[PredictionResponse])
def get_zone_predictions(zone_id: str, db: Session = Depends(get_db)):
    return db.query(Prediction).filter(Prediction.zone_id == zone_id).order_by(Prediction.created_at.desc()).limit(50).all()
