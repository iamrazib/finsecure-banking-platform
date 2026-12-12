from fastapi import (
    APIRouter,
    Depends,
    Request,
    Response
)

from sqlalchemy.orm import Session

from app.db.session import get_db

from app.core.config import settings

from app.core.cookies import (
    validate_request_origin,
    set_refresh_cookie,
    clear_refresh_cookie
)

from app.core.dependencies import get_current_user

from app.models import User

from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RefreshResponse,
    LogoutResponse,
    UserResponse
)

from app.services.auth_service import AuthService


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"]
)


@router.post(
    "/login",
    response_model=LoginResponse,
    dependencies=[
        Depends(validate_request_origin)
    ]
)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):

    service = AuthService(db)

    ip_address = (
        request.client.host
        if request.client
        else None
    )

    result, refresh_token = service.login(
        username=payload.username,
        password=payload.password.get_secret_value(),
        ip_address=ip_address,
        user_agent=request.headers.get("user-agent")
    )

    set_refresh_cookie(
        response=response,
        refresh_token=refresh_token,
        max_age=(
            settings.REFRESH_TOKEN_EXPIRE_DAYS
            * 24 * 60 * 60
        )
    )

    response.headers["Cache-Control"] = "no-store"

    return result


@router.post(
    "/refresh",
    response_model=RefreshResponse,
    dependencies=[
        Depends(validate_request_origin)
    ]
)
def refresh(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):

    refresh_token = request.cookies.get(
        settings.REFRESH_COOKIE_NAME,
        ""
    )

    service = AuthService(db)

    result, new_refresh_token, max_age = (
        service.refresh(refresh_token)
    )

    set_refresh_cookie(
        response=response,
        refresh_token=new_refresh_token,
        max_age=max_age
    )

    response.headers["Cache-Control"] = "no-store"

    return result


@router.post(
    "/logout",
    response_model=LogoutResponse,
    dependencies=[
        Depends(validate_request_origin)
    ]

)
def logout(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):

    refresh_token = request.cookies.get(
        settings.REFRESH_COOKIE_NAME
    )

    service = AuthService(db)

    service.logout(refresh_token)

    clear_refresh_cookie(response)

    response.headers["Cache-Control"] = "no-store"

    return LogoutResponse(
        message="Logged out successfully"
    )


@router.get(
    "/me",
    response_model=UserResponse
)
def get_profile(
    response: Response,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    service = AuthService(db)
    response.headers["Cache-Control"] = "no-store"
    return service.build_user_response(current_user)


@router.get("/permissions")
def get_permissions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    service = AuthService(db)

    return {

        "username": current_user.username,
        "roles": (
            service.user_repository
            .get_roles(current_user)
        ),
        "permissions": (
            service.user_repository
            .get_permissions(current_user)
        )

    }