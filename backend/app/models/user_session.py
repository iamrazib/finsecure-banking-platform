from datetime import datetime

from sqlalchemy import (
    Integer,
    String,
    ForeignKey,
    Boolean,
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


class UserSession(Base):

    __tablename__ = "UserSessions"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("Users.id"),
        nullable=False,
        index=True
    )

    refresh_token_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        unique=True
    )

    ip_address: Mapped[str | None] = mapped_column(
        String(45),
        nullable=True
    )

    user_agent: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DATETIME2(),
        nullable=False,
        server_default=func.sysutcdatetime()
    )

    expires_at: Mapped[datetime] = mapped_column(
        DATETIME2(),
        nullable=False
    )

    last_activity_at: Mapped[datetime | None] = (
        mapped_column(
            DATETIME2(),
            nullable=True
        )
    )

    is_revoked: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("0")
    )

    revoked_at: Mapped[datetime | None] = (
        mapped_column(
            DATETIME2(),
            nullable=True
        )
    )

    revoked_reason: Mapped[str | None] = (
        mapped_column(
            String(150),
            nullable=True
        )
    )

    user: Mapped["User"] = relationship(
        back_populates="sessions"
    )