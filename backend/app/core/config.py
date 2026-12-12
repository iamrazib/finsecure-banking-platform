from pathlib import Path

from typing import Literal

from pydantic import Field, SecretStr, field_validator

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):

    # Application settings
    APP_NAME: str = "FinSecure"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"

    # Database settings
    DB_SERVER: str
    DB_NAME: str
    DB_DRIVER: str

    DB_TRUST_SERVER_CERTIFICATE: str = "no"


    # JWT settings

    JWT_SECRET_KEY: SecretStr
    JWT_ALGORITHM: Literal["HS256"] = "HS256"
    JWT_ISSUER: str = "FinSecure"
    JWT_AUDIENCE: str = "FinSecureClient"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=15,
        gt=0
    )

    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(
        default=7,
        gt=0
    )

    # Account security settings

    MAX_FAILED_LOGIN_ATTEMPTS: int = Field(
        default=5,
        gt=0
    )

    ACCOUNT_LOCKOUT_MINUTES: int = Field(
        default=15,
        gt=0
    )

    @field_validator("JWT_SECRET_KEY")
    @classmethod
    def validate_jwt_secret(
        cls,
        value: SecretStr
    ) -> SecretStr:

        secret = value.get_secret_value()

        if len(secret.encode("utf-8")) < 32:
            raise ValueError(
                "JWT secret must contain at least 32 bytes"
            )

        if secret.startswith(("REPLACE_", "GENERATE_")):
            raise ValueError(
                "Generate a real JWT secret before starting"
            )

        return value

    # Cookie settings
    REFRESH_COOKIE_NAME: str = "finsecure_refresh"
    COOKIE_SECURE: bool = False

    # Application origins
    FRONTEND_ORIGIN: str = "http://127.0.0.1:5173"
    BACKEND_ORIGIN: str = "http://127.0.0.1:8000"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()