
from fastapi import FastAPI

app = FastAPI(
    title="AutoOps AI API",
    description="AI-powered monitoring, debugging and automation platform",
    version="1.0.0"
)


@app.get("/")
async def root():
    return {
        "message": "Welcome to AutoOps AI"
    }


@app.get("/api/v1/health")
async def health_check():
    return {
        "status": "healthy",
        "application": "AutoOps AI"
    }
