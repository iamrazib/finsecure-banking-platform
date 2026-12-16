from datetime import datetime

from sqlalchemy import (
    Integer,
    String,
    Unicode,
    ForeignKey,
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


class BeneficiaryAction(Base):

    __tablename__ = "BeneficiaryActions"

    __table_args__ = (

        CheckConstraint(
            "action IN "
            "('CREATED', 'APPROVED', 'REJECTED', 'DEACTIVATED')",
            name="valid_beneficiary_action"
        ),

        CheckConstraint(
            "previous_status IS NULL "
            "OR previous_status IN "
            "('PENDING', 'ACTIVE', 'REJECTED', 'INACTIVE')",
            name="valid_previous_beneficiary_status"
        ),

        CheckConstraint(
            "new_status IN "
            "('PENDING', 'ACTIVE', 'REJECTED', 'INACTIVE')",
            name="valid_new_beneficiary_status"
        ),

        CheckConstraint(
            "(action = 'CREATED' "
            "AND previous_status IS NULL "
            "AND new_status = 'PENDING') "
            "OR "
            "(action = 'APPROVED' "
            "AND previous_status IS NOT NULL "
            "AND previous_status = 'PENDING' "
            "AND new_status = 'ACTIVE') "
            "OR "
            "(action = 'REJECTED' "
            "AND previous_status IS NOT NULL "
            "AND previous_status = 'PENDING' "
            "AND new_status = 'REJECTED') "
            "OR "
            "(action = 'DEACTIVATED' "
            "AND previous_status IS NOT NULL "
            "AND previous_status = 'ACTIVE' "
            "AND new_status = 'INACTIVE')",
            name="valid_beneficiary_action_transition"
        ),

    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    beneficiary_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("Beneficiaries.id"),
        nullable=False,
        index=True
    )

    performed_by: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("Users.id"),
        nullable=False,
        index=True
    )

    action: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    previous_status: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    new_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    remarks: Mapped[str | None] = mapped_column(
        Unicode(500),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DATETIME2(),
        nullable=False,
        server_default=func.sysutcdatetime()
    )


    beneficiary: Mapped["Beneficiary"] = relationship(
        back_populates="actions"
    )

    performer: Mapped["User"] = relationship(
        foreign_keys=[performed_by]
    )