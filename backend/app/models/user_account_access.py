from datetime import datetime

from sqlalchemy import (
    Integer,
    Boolean,
    ForeignKey,
    CheckConstraint,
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


class UserAccountAccess(Base):

    __tablename__ = "UserAccountAccess"

    __table_args__ = (

        CheckConstraint(
            "can_debit = 0 OR can_view = 1",
            name="debit_requires_view"
        ),

        CheckConstraint(
            "can_approve = 0 OR can_view = 1",
            name="approval_requires_view"
        ),

    )

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("Users.id"),
        primary_key=True
    )

    account_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("Accounts.id"),
        primary_key=True,
        index=True
    )

    can_view: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("0")
    )

    can_debit: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("0")
    )

    can_approve: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("0")
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("1")
    )

    assigned_at: Mapped[datetime] = mapped_column(
        DATETIME2(),
        nullable=False,
        server_default=func.sysutcdatetime()
    )

    user: Mapped["User"] = relationship(
        back_populates="account_access"
    )

    account: Mapped["Account"] = relationship(
        back_populates="user_access"
    )