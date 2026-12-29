from fastapi import FastAPI
from backend.api.resume import router as resume_router

app = FastAPI(
    title="ApplyLens",
    description="AI-Powered Internship Intelligence Platform",
    version="1.0.0"
)

app.include_router(
    resume_router,
    prefix="/api",
    tags=["Resume"]
)


@app.get("/")
def home():
    return {
        "message": "Welcome to ApplyLens"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }