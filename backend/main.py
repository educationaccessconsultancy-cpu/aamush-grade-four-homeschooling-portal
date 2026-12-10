from fastapi import FastAPI

from backend.routers import payments
from backend.database import Base, engine
from backend import models


app = FastAPI(
    title="AAMUSH Academy API",
    description="Backend services for the Grade Four Homeschooling Portal",
    version="1.0.0"
)


@app.on_event("startup")
def create_database_tables():
    if engine is not None:
        Base.metadata.create_all(bind=engine)


# Register application routers
app.include_router(payments.router)


@app.get("/")
def home():
    return {
        "system": "AAMUSH Academy",
        "message": "Backend API is running",
        "status": "operational"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "AAMUSH Academy API"
    }