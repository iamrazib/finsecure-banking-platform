from datetime import datetime

from sqlalchemy import (
    Integer,
    String,
    Unicode,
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


class Permission(Base):

    __tablename__ = "Permissions"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    code: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        Unicode(100),
        nullable=False
    )

    description: Mapped[str | None] = (
        mapped_column(
            Unicode(250),
            nullable=True
        )
    )

    module: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("1")
    )

    created_at: Mapped[datetime] = mapped_column(
        DATETIME2(),
        nullable=False,
        server_default=func.sysutcdatetime()
    )

    roles: Mapped[list["Role"]] = relationship(
        secondary="RolePermissions",
        back_populates="permissions"
    )