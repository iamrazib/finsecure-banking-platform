from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    Numeric,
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


class TransactionLimit(Base):

    __tablename__ = "TransactionLimits"

    __table_args__ = (

        CheckConstraint(
            "per_transaction_limit > 0",
            name="positive_transaction_limit"
        ),

        CheckConstraint(
            "daily_limit > 0",
            name="positive_daily_limit"
        ),

        CheckConstraint(
            "per_transaction_limit <= daily_limit",
            name="valid_limit_relationship"
        ),

    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    account_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("Accounts.id"),
        nullable=False,
        unique=True
    )

    per_transaction_limit: Mapped[Decimal] = (
        mapped_column(
            Numeric(19, 2),
            nullable=False
        )
    )

    daily_limit: Mapped[Decimal] = mapped_column(
        Numeric(19, 2),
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

    updated_at: Mapped[datetime | None] = (
        mapped_column(
            DATETIME2(),
            nullable=True,
            onupdate=func.sysutcdatetime()
        )
    )

    account: Mapped["Account"] = relationship(
        back_populates="transaction_limit"
    )