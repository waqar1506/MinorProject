from sqlalchemy import Column, String, Float, Integer, DateTime
from sqlalchemy.sql import func
import uuid
from app.services.database import Base

class RainfallData(Base):
    __tablename__ = "rainfall_data"
    record_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    zone_id = Column(String, nullable=False)
    station_id = Column(String)
    timestamp = Column(DateTime, nullable=False)
    intensity_mmhr = Column(Float, nullable=False)
    accumulated_mm = Column(Float, nullable=False)
    duration_min = Column(Integer)
    source = Column(String)
    created_at = Column(DateTime, server_default=func.now())
