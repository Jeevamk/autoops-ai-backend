
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_db

from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.projects import router as projects_router

import logging
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)


app = FastAPI(
    title="AutoOps AI API",
    description="AI-powered monitoring, debugging and automation platform",
    version="1.0.0"
)


app.include_router(auth_router, prefix="/api/v1")
app.include_router(projects_router, prefix="/api/v1")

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


@app.get("/api/v1/health/database")
def database_health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except SQLAlchemyError:
        logger.exception("Database connection failed")

        raise HTTPException(
            status_code=503,
            detail="Database connection failed. Check backend logs."
        )

