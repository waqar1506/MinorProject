from sqlalchemy import Column, String, Float, Integer, DateTime
from sqlalchemy.sql import func
import uuid
from app.services.database import Base

class Zone(Base):
    __tablename__ = "zones"
    zone_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    zone_name = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    area_sqkm = Column(Float, nullable=False)
    elevation_avg = Column(Float)
    slope_avg = Column(Float)
    land_use_type = Column(String)
    population = Column(Integer)
    created_at = Column(DateTime, server_default=func.now())
