from sqlalchemy import (
    Table,
    Column,
    Integer,
    ForeignKey
)

from app.db.base import Base


role_permissions = Table(

    "RolePermissions",

    Base.metadata,

    Column(
        "role_id",
        Integer,
        ForeignKey("Roles.id"),
        primary_key=True
    ),

    Column(
        "permission_id",
        Integer,
        ForeignKey("Permissions.id"),
        primary_key=True
    )
)