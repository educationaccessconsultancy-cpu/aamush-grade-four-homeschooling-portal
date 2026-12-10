
from fastapi import FastAPI

from backend.routers import payments

app = FastAPI(
    title="AAMUSH Academy API",
    description="Backend services for the Grade Four Homeschooling Portal",
    version="1.0.0"
)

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
