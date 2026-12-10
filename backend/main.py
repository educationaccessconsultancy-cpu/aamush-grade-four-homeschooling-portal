from fastapi import FastAPI

app = FastAPI(
    title="AAMUSH Academy API",
    description="Backend services for the Grade Four Homeschooling Portal",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "system": "AAMUSH Academy",
        "message": "Backend API is running",
        "status": "operational"
}
