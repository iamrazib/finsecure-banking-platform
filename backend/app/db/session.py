from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

from app.core.config import settings


connection_string = (
    f"DRIVER={{{settings.DB_DRIVER}}};"
    f"SERVER={settings.DB_SERVER};"
    f"DATABASE={settings.DB_NAME};"
    "Trusted_Connection=yes;"
    "Encrypt=yes;"
    f"TrustServerCertificate="
    f"{settings.DB_TRUST_SERVER_CERTIFICATE};"
)


database_url = URL.create(
    "mssql+pyodbc",
    query={
        "odbc_connect": connection_string
    }
)


engine = create_engine(
    database_url,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
    echo=False
)


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()