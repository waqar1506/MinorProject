from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class PredictionBase(BaseModel):
    zone_id: str
    timestamp: datetime
    probability: float
    severity: str
    confidence: Optional[float] = None
    model_used: Optional[str] = None
    features_used: Optional[Dict[str, Any]] = None

class PredictionCreate(PredictionBase):
    pass

class PredictionResponse(PredictionBase):
    prediction_id: str
    created_at: datetime
    class Config:
        from_attributes = True
