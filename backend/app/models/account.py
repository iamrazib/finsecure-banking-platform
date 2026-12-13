from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    String,
    Unicode,
    Numeric,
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


class Account(Base):

    __tablename__ = "Accounts"

    __table_args__ = (

        CheckConstraint(
            "account_type IN ('CURRENT', 'SAVINGS')",
            name="valid_account_type"
        ),

        CheckConstraint(
            "status IN "
            "('ACTIVE', 'DORMANT', 'BLOCKED', 'CLOSED')",
            name="valid_account_status"
        ),

        CheckConstraint(
            "balance >= 0",
            name="non_negative_balance"
        ),

        CheckConstraint(
            "hold_amount >= 0",
            name="non_negative_hold_amount"
        ),

        CheckConstraint(
            "hold_amount <= balance",
            name="valid_hold_amount"
        ),

        CheckConstraint(
            "currency = 'BDT'",
            name="supported_currency"
        ),

    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    customer_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("Customers.id"),
        nullable=False,
        index=True
    )

    account_number: Mapped[str] = mapped_column(
        String(30),
        unique=True,
        nullable=False
    )

    account_title: Mapped[str] = mapped_column(
        Unicode(200),
        nullable=False
    )

    account_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    branch_code: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    branch_name: Mapped[str] = mapped_column(
        Unicode(100),
        nullable=False
    )

    currency: Mapped[str] = mapped_column(
        String(3),
        nullable=False,
        server_default="BDT"
    )

    balance: Mapped[Decimal] = mapped_column(
        Numeric(19, 2),
        nullable=False,
        server_default=text("0")
    )

    hold_amount: Mapped[Decimal] = mapped_column(
        Numeric(19, 2),
        nullable=False,
        server_default=text("0")
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default="ACTIVE"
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

    customer: Mapped["Customer"] = relationship(
        back_populates="accounts"
    )

    user_access: Mapped[
        list["UserAccountAccess"]
    ] = relationship(
        back_populates="account"
    )

    transaction_limit: Mapped[
        "TransactionLimit | None"
    ] = relationship(
        back_populates="account",
        uselist=False
    )

    @property
    def available_balance(self) -> Decimal:

        return self.balance - self.hold_amount