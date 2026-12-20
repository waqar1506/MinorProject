import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.services.database import engine, Base, SessionLocal
from app.services.seed import seed_if_empty
from app.routers import zones, predictions, rainfall, drainage, auth

# Create tables
Base.metadata.create_all(bind=engine)

# Seed the curated dataset on first boot (e.g. a fresh Render deployment)
db = SessionLocal()
try:
    seed_if_empty(db)
finally:
    db.close()

app = FastAPI(
    title="Urban Flood Nowcasting System",
    description="Real-time flood prediction for Delhi/NCR",
    version="1.0.0"
)

# CORS: configurable for deployed frontends (Vercel), localhost allowed in dev
allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "FRONTEND_ORIGINS",
        "http://localhost:5173,http://localhost:5174",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(zones.router)
app.include_router(predictions.router)
app.include_router(rainfall.router)
app.include_router(drainage.router)
app.include_router(auth.router)

@app.get("/")
def root():
    return {"message": "Urban Flood Nowcasting API", "status": "running"}

@app.get("/health")
def health():
    return {"status": "healthy"}
