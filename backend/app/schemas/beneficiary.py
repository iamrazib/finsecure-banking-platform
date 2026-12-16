from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator


BeneficiaryStatus = Literal[
    "PENDING",
    "ACTIVE",
    "REJECTED",
    "INACTIVE"
]


class BeneficiaryCreateRequest(BaseModel):

    source_account_id: int = Field(gt=0)

    destination_account_number: str = Field(
        min_length=1,
        max_length=30
    )

    nickname: str | None = Field(
        default=None,
        max_length=100
    )

    @field_validator(
        "destination_account_number",
        mode="before"
    )
    @classmethod
    def normalize_account_number(cls, value):

        if isinstance(value, str):
            return value.strip().upper()

        return value

    @field_validator("nickname", mode="before")
    @classmethod
    def normalize_nickname(cls, value):

        if isinstance(value, str):
            return value.strip() or None

        return value


class BeneficiaryReviewRequest(BaseModel):

    remarks: str | None = Field(
        default=None,
        max_length=500
    )


class BeneficiaryRejectRequest(BaseModel):

    remarks: str = Field(
        min_length=1,
        max_length=500
    )

    @field_validator("remarks", mode="before")
    @classmethod
    def normalize_remarks(cls, value):

        if isinstance(value, str):
            return value.strip()

        return value


class BeneficiaryFilter(BaseModel):

    search: str | None = Field(
        default=None,
        max_length=100
    )

    source_account_id: int | None = Field(
        default=None,
        gt=0
    )

    status: BeneficiaryStatus | None = None

    page: int = Field(
        default=1,
        ge=1,
        le=100000
    )

    page_size: int = Field(
        default=10,
        ge=1,
        le=100
    )


class BeneficiaryResponse(BaseModel):

    id: int
    source_account_id: int
    source_account_number: str
    destination_account_number: str
    beneficiary_name: str
    nickname: str | None
    status: BeneficiaryStatus
    created_by: str
    reviewed_by: str | None
    review_remarks: str | None
    created_at: datetime
    reviewed_at: datetime | None
    updated_at: datetime | None
    can_approve: bool
    can_reject: bool
    can_deactivate: bool

class BeneficiaryListResponse(BaseModel):

    items: list[BeneficiaryResponse]
    total_records: int
    page: int
    page_size: int
    total_pages: int

class BeneficiarySummaryResponse(BaseModel):

    total_beneficiaries: int
    active_beneficiaries: int
    pending_beneficiaries: int
    rejected_beneficiaries: int
    inactive_beneficiaries: int

class BeneficiaryActionResponse(BaseModel):

    id: int
    action: str
    performed_by: str
    previous_status: str | None
    new_status: str
    remarks: str | None
    created_at: datetime