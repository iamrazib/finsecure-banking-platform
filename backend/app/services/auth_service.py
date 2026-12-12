from datetime import (
    datetime,
    timedelta,
    timezone
)

from uuid import uuid4

from sqlalchemy.orm import Session

from app.core.config import settings

from app.core.exceptions import AuthenticationError

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    generate_refresh_token,
    hash_refresh_token
)

from app.models import User, UserSession

from app.repositories.user_repository import (
    UserRepository
)

from app.repositories.session_repository import (
    SessionRepository
)

from app.schemas.auth import (
    LoginResponse,
    RefreshResponse,
    UserResponse
)


# Used to reduce timing differences for unknown users.

DUMMY_PASSWORD_HASH = hash_password(str(uuid4()))


def utc_now() -> datetime:

    return datetime.now(timezone.utc).replace(
        tzinfo=None
    )


class AuthService:

    def __init__(self, db: Session):

        self.db = db

        self.user_repository = UserRepository(db)

        self.session_repository = SessionRepository(db)


    def build_user_response(
        self,
        user: User
    ) -> UserResponse:

        return UserResponse(

            id=user.id,

            username=user.username,

            full_name=user.full_name,

            email=user.email,

            roles=self.user_repository.get_roles(user),

            permissions=(
                self.user_repository.get_permissions(user)
            )

        )


    def login(
        self,
        username: str,
        password: str,
        ip_address: str | None = None,
        user_agent: str | None = None
    ) -> tuple[LoginResponse, str]:

        username = username.strip()

        user = self.user_repository.get_by_username(

            username,

            lock_for_update=True
        )

        now = utc_now()

        # Unknown user

        if user is None:

            verify_password(
                password,
                DUMMY_PASSWORD_HASH
            )

            raise AuthenticationError()


        # Verify password even for disabled/locked users

        password_valid = verify_password(

            password,

            user.password_hash
        )


        # Disabled account

        if not user.is_active:

            raise AuthenticationError()


        # Existing account lockout

        if user.is_locked:

            if (
                user.locked_until is None
                or user.locked_until > now
            ):

                raise AuthenticationError()


            # Previous lockout has expired

            user.is_locked = False

            user.locked_until = None

            user.failed_login_attempts = 0


        # Incorrect password

        if not password_valid:

            user.failed_login_attempts += 1

            if (
                user.failed_login_attempts
                >= settings.MAX_FAILED_LOGIN_ATTEMPTS
            ):

                user.is_locked = True

                user.locked_until = (

                    now + timedelta(
                        minutes=(
                            settings.ACCOUNT_LOCKOUT_MINUTES
                        )
                    )

                )

                self.session_repository.revoke_all_user_sessions(

                    user_id=user.id,

                    revoked_at=now,

                    reason="Account locked"

                )

            # Failed login attempts must be saved.

            self.db.commit()

            raise AuthenticationError()


        # Successful login

        user.failed_login_attempts = 0

        user.is_locked = False

        user.locked_until = None

        user.last_login_at = now


        # Create refresh token

        refresh_token = generate_refresh_token()


        # Create database session

        user_session = UserSession(

            id=str(uuid4()),

            user_id=user.id,

            refresh_token_hash=hash_refresh_token(
                refresh_token
            ),

            ip_address=(
                ip_address[:45]
                if ip_address
                else None
            ),

            user_agent=(
                user_agent[:500]
                if user_agent
                else None
            ),

            created_at=now,

            expires_at=now + timedelta(
                days=settings.REFRESH_TOKEN_EXPIRE_DAYS
            ),

            last_activity_at=now,

            is_revoked=False

        )

        self.session_repository.create(user_session)


        # Generate access token

        access_token = create_access_token(

            user_id=user.id,

            session_id=user_session.id

        )


        response = LoginResponse(

            access_token=access_token,

            expires_in=(
                settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
            ),

            user=self.build_user_response(user)

        )

        self.db.commit()

        return response, refresh_token


    def refresh(
        self,
        refresh_token: str
    ) -> tuple[RefreshResponse, str, int]:

        if not refresh_token:

            raise AuthenticationError()


        token_hash = hash_refresh_token(refresh_token)


        # Identify the associated user.

        existing_session = (
            self.session_repository
            .get_by_refresh_token_hash(token_hash)
        )

        if existing_session is None:

            raise AuthenticationError()


        # Lock user first to maintain consistent
        # database locking order.

        user = self.user_repository.get_by_id(

            existing_session.user_id,

            lock_for_update=True

        )

        if (
            user is None
            or not user.is_active
            or user.is_locked
        ):

            raise AuthenticationError()


        # Recheck the refresh token after acquiring lock.

        user_session = (
            self.session_repository
            .get_by_refresh_token_hash(

                token_hash,

                lock_for_update=True
            )
        )

        now = utc_now()

        if (

            user_session is None

            or user_session.is_revoked

            or user_session.expires_at <= now

        ):

            raise AuthenticationError()


        # Rotate refresh token

        new_refresh_token = generate_refresh_token()

        user_session.refresh_token_hash = (
            hash_refresh_token(new_refresh_token)
        )

        user_session.last_activity_at = now


        # Create new access token

        access_token = create_access_token(

            user_id=user.id,

            session_id=user_session.id

        )

        remaining_seconds = int(

            (
                user_session.expires_at - now
            ).total_seconds()

        )

        response = RefreshResponse(

            access_token=access_token,

            expires_in=(
                settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
            )

        )

        self.db.commit()

        return (

            response,

            new_refresh_token,

            remaining_seconds

        )


    def logout(self, refresh_token: str | None):

        if not refresh_token:

            return


        token_hash = hash_refresh_token(refresh_token)

        existing_session = (
            self.session_repository
            .get_by_refresh_token_hash(token_hash)
        )

        if existing_session is None:

            return


        # Consistent locking order: User -> Session

        user = self.user_repository.get_by_id(

            existing_session.user_id,

            lock_for_update=True

        )

        if user is None:

            return


        user_session = (
            self.session_repository
            .get_by_refresh_token_hash(

                token_hash,

                lock_for_update=True
            )
        )

        if (

            user_session is not None

            and not user_session.is_revoked

        ):

            user_session.is_revoked = True

            user_session.revoked_at = utc_now()

            user_session.revoked_reason = "User logout"

            self.db.commit()