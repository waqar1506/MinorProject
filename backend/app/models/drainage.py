from sqlalchemy import Column, String, Float, Integer, DateTime
from sqlalchemy.sql import func
import uuid
from app.services.database import Base

class DrainageData(Base):
    __tablename__ = "drainage_data"
    drainage_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    zone_id = Column(String, nullable=False)
    pipe_id = Column(String)
    diameter_mm = Column(Integer)
    capacity_lps = Column(Float)
    current_flow_lps = Column(Float)
    condition_rating = Column(Integer)
    maintenance_status = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    created_at = Column(DateTime, server_default=func.now())
