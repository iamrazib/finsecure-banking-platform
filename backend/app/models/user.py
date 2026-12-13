from datetime import datetime

from sqlalchemy import (
    Boolean,
    Integer,
    String,
    Unicode,
    text,
    func
)

from sqlalchemy.dialects.mssql import DATETIME2

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from app.db.base import Base


class User(Base):

    __tablename__ = "Users"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    username: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    full_name: Mapped[str] = mapped_column(
        Unicode(150),
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(254),
        unique=True,
        nullable=False
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("1")
    )

    is_locked: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("0")
    )

    failed_login_attempts: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("0")
    )

    locked_until: Mapped[datetime | None] = (
        mapped_column(
            DATETIME2(),
            nullable=True
        )
    )

    last_login_at: Mapped[datetime | None] = (
        mapped_column(
            DATETIME2(),
            nullable=True
        )
    )

    created_at: Mapped[datetime] = mapped_column(
        DATETIME2(),
        nullable=False,
        server_default=func.sysutcdatetime()
    )

    updated_at: Mapped[datetime | None] = (
        mapped_column(
            DATETIME2(),
            nullable=True,
            onupdate=func.sysutcdatetime()
        )
    )

    roles: Mapped[list["Role"]] = relationship(
        secondary="UserRoles",
        back_populates="users"
    )

    sessions: Mapped[list["UserSession"]] = relationship(
        back_populates="user"
    )
    
    account_access: Mapped[
        list["UserAccountAccess"]
    ] = relationship(
        back_populates="user"
    )