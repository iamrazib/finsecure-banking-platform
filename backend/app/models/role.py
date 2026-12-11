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


class Role(Base):

    __tablename__ = "Roles"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    name: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    description: Mapped[str | None] = (
        mapped_column(
            Unicode(250),
            nullable=True
        )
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

    users: Mapped[list["User"]] = relationship(
        secondary="UserRoles",
        back_populates="roles"
    )

    permissions: Mapped[list["Permission"]] = (
        relationship(
            secondary="RolePermissions",
            back_populates="roles"
        )
    )