import logging

from fastapi import (
    FastAPI,
    Request,
    HTTPException
)

from fastapi.responses import JSONResponse

from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import text

from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings

from app.core.exceptions import (
    AuthenticationError,
    AuthorizationError,
    ResourceNotFoundError
)

from app.db.session import engine

from app.api.v1.auth import router as auth_router

from app.api.v1.access_test import (
    router as access_test_router
)

from app.api.v1.accounts import (
    router as accounts_router
)

from app.api.v1.beneficiaries import (
    router as beneficiaries_router
)

from app.core.exceptions import (
    BusinessValidationError,
    ConflictError
)

logger = logging.getLogger(__name__)


app = FastAPI(
    title="FinSecure Banking API",
    description=(
        "Secure Digital Banking Transaction "
        "Management System"
    ),
    version=settings.APP_VERSION
)


# CORS configuration

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_ORIGIN,
        settings.BACKEND_ORIGIN
    ],
    allow_credentials=True,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE"
    ],

    allow_headers=[
        "Authorization",
        "Content-Type",
        "Idempotency-Key"
    ]
)


# Global authentication exception handler

@app.exception_handler(AuthenticationError)
async def authentication_exception_handler(
    request: Request,
    exc: AuthenticationError
):

    return JSONResponse(
        status_code=401,
        content={
            "detail": exc.message
        },
        headers={
            "WWW-Authenticate": "Bearer",
            "Cache-Control": "no-store"
        }
    )


# Global authorization exception handler

@app.exception_handler(AuthorizationError)
async def authorization_exception_handler(
    request: Request,
    exc: AuthorizationError
):

    return JSONResponse(
        status_code=403,
        content={
            "detail": exc.message
        }
    )


@app.exception_handler(ResourceNotFoundError)
async def resource_not_found_exception_handler(
    request: Request,
    exc: ResourceNotFoundError
):

    return JSONResponse(
        status_code=404,
        content={
            "detail": exc.message
        },
        headers={
            "Cache-Control": "no-store"
        }
    )

@app.exception_handler(BusinessValidationError)
async def business_validation_exception_handler(
    request: Request,
    exc: BusinessValidationError
):

    return JSONResponse(
        status_code=400,
        content={
            "detail": exc.message
        },
        headers={
            "Cache-Control": "no-store"
        }
    )

@app.exception_handler(ConflictError)
async def conflict_exception_handler(
    request: Request,
    exc: ConflictError
):

    return JSONResponse(
        status_code=409,
        content={
            "detail": exc.message
        },
        headers={
            "Cache-Control": "no-store"
        }
    )


# Register authentication endpoints

app.include_router(auth_router)
app.include_router(accounts_router)
app.include_router(beneficiaries_router)

# Development-only access test endpoints

if settings.APP_ENV == "development":
    app.include_router(access_test_router)


@app.get("/")
def root():

    return {
        "application": settings.APP_NAME,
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