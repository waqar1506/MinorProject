from sqlalchemy import Column, String, Float, Boolean, DateTime, JSON
from sqlalchemy.sql import func
import uuid
from app.services.database import Base

class Prediction(Base):
    __tablename__ = "predictions"
    prediction_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    zone_id = Column(String, nullable=False)
    timestamp = Column(DateTime, nullable=False)
    probability = Column(Float, nullable=False)
    severity = Column(String, nullable=False)
    confidence = Column(Float)
    model_used = Column(String)
    features_used = Column(JSON)
    created_at = Column(DateTime, server_default=func.now())
