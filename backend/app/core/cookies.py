from fastapi import (
    Request,
    Response,
    HTTPException
)

from app.core.config import settings


COOKIE_PATH = "/api/v1/auth"


def validate_request_origin(request: Request):

    origin = request.headers.get("origin")

    trusted_origins = {
        settings.FRONTEND_ORIGIN,
        settings.BACKEND_ORIGIN
    }

    if origin not in trusted_origins:
        raise HTTPException(
            status_code=403,
            detail="Untrusted request origin"
        )


def set_refresh_cookie(
    response: Response,
    refresh_token: str,
    max_age: int
):

    response.set_cookie(
        key=settings.REFRESH_COOKIE_NAME,
        value=refresh_token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="strict",
        max_age=max(0, max_age),
        path=COOKIE_PATH
    )


def clear_refresh_cookie(response: Response):

    response.delete_cookie(
        key=settings.REFRESH_COOKIE_NAME,
        path=COOKIE_PATH,
        secure=settings.COOKIE_SECURE,
        httponly=True,
        samesite="strict"
    )