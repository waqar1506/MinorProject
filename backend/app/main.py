from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.services.database import engine, Base
from app.routers import zones, predictions, rainfall, drainage, auth

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Urban Flood Nowcasting System",
    description="Real-time flood prediction for Delhi/NCR",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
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
