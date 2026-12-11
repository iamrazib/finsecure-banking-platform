from pathlib import Path

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):

    APP_NAME: str = "FinSecure"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"

    DB_SERVER: str
    DB_NAME: str
    DB_DRIVER: str

    DB_TRUST_SERVER_CERTIFICATE: str = "no"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()