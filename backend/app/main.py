
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.config import settings
from app.database import engine
from app.routers.auth import router as auth_router
from app.routers.jobs import router as jobs_router
from app.routers.applications import router as applications_router
from app.routers import interviews
from app.routers import dashboard
from app.routers import alerts
from app.routers import history
from app.routers import users


app = FastAPI(
    title=settings.APP_NAME,
    description="Hiring Pipeline Management System API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["Authorization", "Content-Type"],
)


app.include_router(auth_router)
app.include_router(jobs_router)
app.include_router(applications_router)
app.include_router(interviews.router)
app.include_router(interviews.interviewer_router)
app.include_router(dashboard.router)
app.include_router(alerts.router)
app.include_router(history.router)
app.include_router(users.router)


@app.get("/")
def root():
    return {
        "message": "Hiring Pipeline API is running",
        "status": "success"
    }


@app.get("/health")
def health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "api": "healthy",
            "database": "connected"
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )
