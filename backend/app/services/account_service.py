from sqlalchemy.orm import Session

from app.models import (
    User,
    Account,
    UserAccountAccess,
    TransactionLimit
)

from app.core.exceptions import (
    ResourceNotFoundError,
    AuthorizationError
)

from app.repositories.account_repository import (
    AccountRepository
)

from app.repositories.user_repository import (
    UserRepository
)

from app.schemas.account import (
    AccountFilter,
    AccountResponse,
    AccountDetailResponse,
    AccountAccessResponse,
    AccountLimitResponse,
    AccountListResponse,
    AccountSummaryResponse
)


class AccountService:

    def __init__(self, db: Session):

        self.db = db
        self.repository = AccountRepository(db)
        self.user_repository = UserRepository(db)

    def _get_permissions(
        self,
        current_user: User
    ) -> set[str]:

        permissions = set(
            self.user_repository.get_permissions(
                current_user
            )
        )

        if "ACCOUNT_VIEW" not in permissions:

            raise AuthorizationError(
                "Permission denied"
            )

        return permissions


    def _build_access_response(
        self,
        account: Account,
        access: UserAccountAccess,
        permissions: set[str]
    ) -> AccountAccessResponse:

        can_view = (
            access.is_active
            and access.can_view
            and "ACCOUNT_VIEW" in permissions
        )

        return AccountAccessResponse(
            account_id=account.id,
            can_view=can_view,
            can_debit=(
                can_view
                and access.can_debit
                and "TRANSACTION_CREATE" in permissions
            ),

            can_approve=(
                can_view
                and access.can_approve
                and "TRANSACTION_APPROVE" in permissions
            )

        )


    def _build_limit_response(
        self,
        limit: TransactionLimit
    ) -> AccountLimitResponse:

        return AccountLimitResponse(
            account_id=limit.account_id,
            per_transaction_limit=(
                limit.per_transaction_limit
            ),
            daily_limit=limit.daily_limit,
            is_active=limit.is_active
        )


    def _build_account_response(
        self,
        account: Account,
        access: UserAccountAccess,
        permissions: set[str]
    ) -> AccountResponse:

        return AccountResponse(
            id=account.id,
            account_number=account.account_number,
            account_title=account.account_title,
            account_type=account.account_type,
            currency=account.currency,
            balance=account.balance,
            hold_amount=account.hold_amount,
            available_balance=account.available_balance,
            branch_code=account.branch_code,
            branch_name=account.branch_name,
            status=account.status,

            access=self._build_access_response(
                account,
                access,
                permissions
            )
        )

    def _get_authorized_account(
        self,
        current_user: User,
        account_id: int
    ):

        record = self.repository.get_account_by_id(
            user_id=current_user.id,
            account_id=account_id
        )

        if record is None:
            raise ResourceNotFoundError(
                "Account not found"
            )

        return record

    def list_accounts(
        self,
        current_user: User,
        filters: AccountFilter
    ) -> AccountListResponse:

        permissions = self._get_permissions(
            current_user
        )

        records, total_records = (
            self.repository.get_accounts(
                user_id=current_user.id,
                filters=filters
            )
        )


        items = [
            self._build_account_response(
                account,
                access,
                permissions
            )
            for account, access in records
        ]

        total_pages = (
            total_records + filters.page_size - 1
        ) // filters.page_size


        return AccountListResponse(
            items=items,
            total_records=total_records,
            page=filters.page,
            page_size=filters.page_size,
            total_pages=total_pages
        )


    def get_summary(
        self,
        current_user: User
    ) -> AccountSummaryResponse:

        self._get_permissions(current_user)

        summary = self.repository.get_account_summary(
            current_user.id
        )

        return AccountSummaryResponse(
            **dict(summary)
        )


    def get_account_details(
        self,
        current_user: User,
        account_id: int
    ) -> AccountDetailResponse:

        permissions = self._get_permissions(
            current_user
        )

        account, access = self._get_authorized_account(
            current_user,
            account_id
        )

        base_response = self._build_account_response(
            account,
            access,
            permissions
        )

        transaction_limit = None

        if account.transaction_limit is not None:
            transaction_limit = self._build_limit_response(
                account.transaction_limit
            )


        return AccountDetailResponse(

            **base_response.model_dump(),

            customer_number=(
                account.customer.customer_number
            ),

            customer_name=account.customer.full_name,
            customer_type=account.customer.customer_type,
            created_at=account.created_at,
            updated_at=account.updated_at,
            transaction_limit=transaction_limit
        )


    def get_account_limits(
        self,
        current_user: User,
        account_id: int
    ) -> AccountLimitResponse:

        self._get_permissions(current_user)

        account, _ = self._get_authorized_account(
            current_user,
            account_id
        )

        if account.transaction_limit is None:

            raise ResourceNotFoundError(
                "Transaction limit not found"
            )

        return self._build_limit_response(
            account.transaction_limit
        )


    def get_account_access(
        self,
        current_user: User,
        account_id: int
    ) -> AccountAccessResponse:

        permissions = self._get_permissions(
            current_user
        )

        account, access = self._get_authorized_account(
            current_user,
            account_id
        )

        return self._build_access_response(
            account,
            access,
            permissions
        )