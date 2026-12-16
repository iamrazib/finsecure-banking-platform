from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


AccountType = Literal[
    "CURRENT",
    "SAVINGS"
]

AccountStatus = Literal[
    "ACTIVE",
    "DORMANT",
    "BLOCKED",
    "CLOSED"
]


class AccountFilter(BaseModel):

    search: str | None = Field(
        default=None,
        max_length=100
    )

    account_type: AccountType | None = None

    status: AccountStatus | None = None

    page: int = Field(
        default=1,
        ge=1
    )

    page_size: int = Field(
        default=10,
        ge=1,
        le=100
    )


class AccountAccessResponse(BaseModel):

    account_id: int

    can_view: bool

    can_debit: bool

    can_approve: bool


class AccountLimitResponse(BaseModel):

    account_id: int

    per_transaction_limit: Decimal

    daily_limit: Decimal

    is_active: bool


class AccountResponse(BaseModel):

    id: int

    account_number: str

    account_title: str

    account_type: AccountType

    currency: str

    balance: Decimal

    hold_amount: Decimal

    available_balance: Decimal

    branch_code: str

    branch_name: str

    status: AccountStatus

    access: AccountAccessResponse


class AccountDetailResponse(AccountResponse):

    customer_number: str

    customer_name: str

    customer_type: str

    created_at: datetime

    updated_at: datetime | None

    transaction_limit: AccountLimitResponse | None


class AccountListResponse(BaseModel):

    items: list[AccountResponse]

    total_records: int

    page: int

    page_size: int

    total_pages: int


class AccountSummaryResponse(BaseModel):

    total_accounts: int

    active_accounts: int

    dormant_accounts: int

    blocked_accounts: int

    closed_accounts: int

    total_ledger_balance: Decimal

    total_hold_amount: Decimal

    total_available_balance: Decimal

    currency: str = "BDT"