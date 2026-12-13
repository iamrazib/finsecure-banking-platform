from datetime import datetime

from sqlalchemy import (
    Integer,
    String,
    Unicode,
    CheckConstraint,
    func
)

from sqlalchemy.dialects.mssql import DATETIME2

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from app.db.base import Base


class Customer(Base):

    __tablename__ = "Customers"

    __table_args__ = (

        CheckConstraint(
            "customer_type IN "
            "('INDIVIDUAL', 'CORPORATE')",
            name="valid_customer_type"
        ),

        CheckConstraint(
            "status IN ('ACTIVE', 'INACTIVE')",
            name="valid_customer_status"
        ),

    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    customer_number: Mapped[str] = mapped_column(
        String(30),
        unique=True,
        nullable=False
    )

    full_name: Mapped[str] = mapped_column(
        Unicode(200),
        nullable=False
    )

    customer_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    email: Mapped[str | None] = mapped_column(
        String(254),
        nullable=True
    )

    mobile_number: Mapped[str | None] = (
        mapped_column(
            String(20),
            nullable=True
        )
    )

    address: Mapped[str | None] = mapped_column(
        Unicode(500),
        nullable=True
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

    accounts: Mapped[list["Account"]] = relationship(
        back_populates="customer"
    )