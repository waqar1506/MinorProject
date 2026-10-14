from sqlalchemy import Column, String, Float, Boolean, DateTime
from sqlalchemy.sql import func
import uuid
from app.services.database import Base

class Alert(Base):
    __tablename__ = "alerts"
    alert_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    zone_id = Column(String, nullable=False)
    severity = Column(String, nullable=False)
    message = Column(String, nullable=False)
    probability = Column(Float, nullable=False)
    acknowledged = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())
