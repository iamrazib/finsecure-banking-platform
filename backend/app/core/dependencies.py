import jwt

from fastapi import (
    Depends,
    HTTPException,
    status
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from sqlalchemy.orm import Session

from app.db.session import get_db

from app.core.security import decode_access_token

from app.models import User

from app.repositories.user_repository import (
    UserRepository
)

from app.repositories.session_repository import (
    SessionRepository
)

from app.services.auth_service import utc_now


bearer_scheme = HTTPBearer(
    auto_error=False
)


def unauthorized_exception():

    return HTTPException(

        status_code=status.HTTP_401_UNAUTHORIZED,

        detail="Invalid or expired authentication",

        headers={
            "WWW-Authenticate": "Bearer"
        }

    )


def get_current_user(

    credentials: HTTPAuthorizationCredentials | None = (
        Depends(bearer_scheme)
    ),

    db: Session = Depends(get_db)

) -> User:

    if credentials is None:

        raise unauthorized_exception()


    try:

        payload = decode_access_token(
            credentials.credentials
        )

        user_id = int(payload["sub"])

        session_id = payload["sid"]

        if (
            not isinstance(session_id, str)
            or len(session_id) != 36
        ):

            raise ValueError("Invalid session ID")


    except (
        jwt.InvalidTokenError,
        ValueError,
        TypeError,
        KeyError
    ):

        raise unauthorized_exception()


    user_repository = UserRepository(db)

    session_repository = SessionRepository(db)


    user = user_repository.get_by_id(user_id)

    if (

        user is None

        or not user.is_active

        or user.is_locked

    ):

        raise unauthorized_exception()


    user_session = session_repository.get_by_id(
        session_id
    )

    if (

        user_session is None

        or user_session.user_id != user_id

        or user_session.is_revoked

        or user_session.expires_at <= utc_now()

    ):

        raise unauthorized_exception()


    return user


def require_permission(permission_code: str):

    def permission_checker(

        current_user: User = Depends(get_current_user),

        db: Session = Depends(get_db)

    ) -> User:

        repository = UserRepository(db)

        permissions = repository.get_permissions(
            current_user
        )

        if permission_code not in permissions:

            raise HTTPException(

                status_code=status.HTTP_403_FORBIDDEN,

                detail="Permission denied"

            )

        return current_user


    return permission_checker


def require_role(role_name: str):

    def role_checker(

        current_user: User = Depends(get_current_user),

        db: Session = Depends(get_db)

    ) -> User:

        repository = UserRepository(db)

        roles = repository.get_roles(current_user)

        if role_name not in roles:

            raise HTTPException(

                status_code=status.HTTP_403_FORBIDDEN,

                detail="Required role not assigned"

            )

        return current_user


    return role_checker