from pydantic_settings import BaseSettings
import os

class Settings(BaseSettings):
    DATABASE_URL: str = f"sqlite:///{os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'urban_flood.db')}"
    SECRET_KEY: str = "change-in-production"
    ALGORITHM: str = "HS256"

settings = Settings()
