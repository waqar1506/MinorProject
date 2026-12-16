from sqlalchemy import Column, String, DateTime
from sqlalchemy.sql import func
import uuid
from app.services.database import Base

class User(Base):
    __tablename__ = "users"
    user_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String, unique=True, nullable=False, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    role = Column(String, default="viewer")
    created_at = Column(DateTime, server_default=func.now())
