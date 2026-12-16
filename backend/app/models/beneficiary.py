from datetime import datetime

from sqlalchemy import (
    Integer,
    String,
    Unicode,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    func
)

from sqlalchemy.dialects.mssql import DATETIME2

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from app.db.base import Base


class Beneficiary(Base):

    __tablename__ = "Beneficiaries"

    __table_args__ = (

        UniqueConstraint(
            "source_account_id",
            "destination_account_id",
            name="uq_beneficiary_account_pair"
        ),

        CheckConstraint(
            "source_account_id <> destination_account_id",
            name="different_beneficiary_accounts"
        ),

        CheckConstraint(
            "status IN "
            "('PENDING', 'ACTIVE', 'REJECTED', 'INACTIVE')",
            name="valid_beneficiary_status"
        ),

        CheckConstraint(
            "reviewed_by IS NULL "
            "OR reviewed_by <> created_by",
            name="beneficiary_no_self_approval"
        ),

        CheckConstraint(
            "(reviewed_by IS NULL AND reviewed_at IS NULL) "
            "OR "
            "(reviewed_by IS NOT NULL AND reviewed_at IS NOT NULL)",
            name="valid_beneficiary_review"
        ),

        CheckConstraint(
            "(status = 'PENDING' AND reviewed_by IS NULL) "
            "OR "
            "(status IN ('ACTIVE', 'REJECTED', 'INACTIVE') "
            "AND reviewed_by IS NOT NULL)",
            name="valid_beneficiary_review_status"
        ),

    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    source_account_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("Accounts.id"),
        nullable=False,
        index=True
    )

    destination_account_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("Accounts.id"),
        nullable=False,
        index=True
    )

    beneficiary_name: Mapped[str] = mapped_column(
        Unicode(200),
        nullable=False
    )

    nickname: Mapped[str | None] = mapped_column(
        Unicode(100),
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default="PENDING",
        index=True
    )

    created_by: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("Users.id"),
        nullable=False
    )

    reviewed_by: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("Users.id"),
        nullable=True
    )

    review_remarks: Mapped[str | None] = mapped_column(
        Unicode(500),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DATETIME2(),
        nullable=False,
        server_default=func.sysutcdatetime()
    )

    reviewed_at: Mapped[datetime | None] = mapped_column(
        DATETIME2(),
        nullable=True
    )

    updated_at: Mapped[datetime | None] = mapped_column(
        DATETIME2(),
        nullable=True,
        onupdate=func.sysutcdatetime()
    )


    source_account: Mapped["Account"] = relationship(
        foreign_keys=[source_account_id]
    )

    destination_account: Mapped["Account"] = relationship(
        foreign_keys=[destination_account_id]
    )

    creator: Mapped["User"] = relationship(
        foreign_keys=[created_by]
    )

    reviewer: Mapped["User | None"] = relationship(
        foreign_keys=[reviewed_by]
    )

    actions: Mapped[
        list["BeneficiaryAction"]
    ] = relationship(
        back_populates="beneficiary"
    )