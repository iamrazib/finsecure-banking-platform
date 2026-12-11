import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.db.session import engine
from app.core.config import settings


logger = logging.getLogger(__name__)

app = FastAPI(
    title="FinSecure Banking API",
    description=(
        "Secure Digital Banking Transaction "
        "Management System"
    ),
    version=settings.APP_VERSION
)

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"]
)


@app.get("/")
def root():
    return {
        "application": "FinSecure",
        "message": "Welcome to FinSecure Banking API",
        "version": settings.APP_VERSION
    }


@app.get("/health/live", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "FinSecure Backend"
    }

@app.get("/health/ready", tags=["Health"])
def database_health_check():

    try:
        with engine.connect() as connection:

            connection.execute(
                text("SELECT 1")
            )

        return {
            "status": "healthy",
            "database": "connected",
            "service": settings.APP_NAME
        }

    except SQLAlchemyError:

        logger.exception(
            "Database health check failed"
        )

        raise HTTPException(
            status_code=503,
            detail="Database connection unavailable"
        )
    