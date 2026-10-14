from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ZoneBase(BaseModel):
    zone_name: str
    latitude: float
    longitude: float
    area_sqkm: float
    elevation_avg: Optional[float] = None
    slope_avg: Optional[float] = None
    land_use_type: Optional[str] = None
    population: Optional[int] = None

class ZoneCreate(ZoneBase):
    pass

class ZoneResponse(ZoneBase):
    zone_id: str
    created_at: datetime
    class Config:
        from_attributes = True
