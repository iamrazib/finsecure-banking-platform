from sqlalchemy import (
    Table,
    Column,
    Integer,
    ForeignKey,
    func
)

from sqlalchemy.dialects.mssql import DATETIME2

from app.db.base import Base


user_roles = Table(

    "UserRoles",

    Base.metadata,

    Column(
        "user_id",
        Integer,
        ForeignKey("Users.id"),
        primary_key=True
    ),

    Column(
        "role_id",
        Integer,
        ForeignKey("Roles.id"),
        primary_key=True
    ),

    Column(
        "assigned_at",
        DATETIME2(),
        nullable=False,
        server_default=func.sysutcdatetime()
    )
)