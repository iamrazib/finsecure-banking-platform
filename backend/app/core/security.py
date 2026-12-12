import hashlib
import secrets

from datetime import (
    datetime,
    timedelta,
    timezone
)

import jwt

from pwdlib import PasswordHash

from app.core.config import settings


password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:

    return password_hasher.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:

    return password_hasher.verify(
        plain_password,
        hashed_password
    )


def create_access_token(
    user_id: int,
    session_id: str
) -> str:

    now = datetime.now(timezone.utc)

    expires_at = now + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {

        "sub": str(user_id),
        "sid": session_id,
        "type": "access",
        "iss": settings.JWT_ISSUER,
        "aud": settings.JWT_AUDIENCE,
        "iat": now,
        "nbf": now,
        "exp": expires_at,
        "jti": secrets.token_hex(16)
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY.get_secret_value(),
        algorithm=settings.JWT_ALGORITHM
    )


def decode_access_token(token: str) -> dict:

    payload = jwt.decode(

        token,
        settings.JWT_SECRET_KEY.get_secret_value(),
        algorithms=[settings.JWT_ALGORITHM],
        issuer=settings.JWT_ISSUER,
        audience=settings.JWT_AUDIENCE,
        options={
            "require": [
                "sub",
                "sid",
                "type",
                "exp",
                "iat",
                "nbf",
                "iss",
                "aud",
                "jti"
            ]
        }
    )

    if payload.get("type") != "access":

        raise jwt.InvalidTokenError(
            "Invalid token type"
        )

    return payload


def generate_refresh_token() -> str:

    return secrets.token_urlsafe(48)


def hash_refresh_token(token: str) -> str:

    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()
