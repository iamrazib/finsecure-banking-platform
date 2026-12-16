from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError

from sqlalchemy.orm import Session

from app.models import (
    User,
    Beneficiary,
    BeneficiaryAction,
    UserAccountAccess
)

from app.core.exceptions import (
    AuthorizationError,
    ResourceNotFoundError,
    BusinessValidationError,
    ConflictError
)

from app.repositories.beneficiary_repository import (
    BeneficiaryRepository
)

from app.repositories.user_repository import (
    UserRepository
)

from app.schemas.beneficiary import (
    BeneficiaryCreateRequest,
    BeneficiaryFilter,
    BeneficiaryResponse,
    BeneficiaryListResponse,
    BeneficiarySummaryResponse,
    BeneficiaryActionResponse
)


class BeneficiaryService:

    def __init__(self, db: Session):
        self.db = db
        self.repository = BeneficiaryRepository(db)
        self.user_repository = UserRepository(db)


    def _utc_now(self):
        return datetime.now(
            timezone.utc
        ).replace(tzinfo=None)


    def _require_permissions(
        self,
        current_user: User,
        *required_permissions: str
    ):

        permissions = set(
            self.user_repository.get_permissions(
                current_user
            )
        )

        if not set(required_permissions).issubset(
            permissions
        ):

            raise AuthorizationError(
                "Permission denied"
            )

        return permissions


    def _build_response(
        self,
        beneficiary: Beneficiary,
        access: UserAccountAccess,
        permissions: set[str],
        current_user_id: int
    ) -> BeneficiaryResponse:

        can_review = (

            access.is_active
            and access.can_view
            and access.can_approve
            and beneficiary.created_by
            != current_user_id
        )

        is_pending = beneficiary.status == "PENDING"

        return BeneficiaryResponse(
            id=beneficiary.id,
            source_account_id=(
                beneficiary.source_account_id
            ),
            source_account_number=(
                beneficiary.source_account.account_number
            ),
            destination_account_number=(
                beneficiary.destination_account.account_number
            ),
            beneficiary_name=(
                beneficiary.beneficiary_name
            ),
            nickname=beneficiary.nickname,
            status=beneficiary.status,
            created_by=(
                beneficiary.creator.username
            ),
            reviewed_by=(
                beneficiary.reviewer.username
                if beneficiary.reviewer
                else None
            ),
            review_remarks=(
                beneficiary.review_remarks
            ),

            created_at=beneficiary.created_at,
            reviewed_at=beneficiary.reviewed_at,
            updated_at=beneficiary.updated_at,
            can_approve=(
                can_review
                and is_pending
                and "BENEFICIARY_APPROVE" in permissions
            ),

            can_reject=(
                can_review
                and is_pending
                and "BENEFICIARY_REJECT" in permissions
            ),

            can_deactivate=(
                can_review
                and beneficiary.status == "ACTIVE"
                and "BENEFICIARY_DEACTIVATE" in permissions
            )
        )


    def _get_authorized_beneficiary(
        self,
        current_user: User,
        beneficiary_id: int
    ):

        record = self.repository.get_by_id(
            current_user.id,
            beneficiary_id
        )

        if record is None:
            raise ResourceNotFoundError(
                "Beneficiary not found"
            )

        return record


    def _add_action(
        self,
        beneficiary_id: int,
        user_id: int,
        action: str,
        previous_status: str | None,
        new_status: str,
        remarks: str | None = None
    ):

        self.repository.add_action(
            BeneficiaryAction(
                beneficiary_id=beneficiary_id,
                performed_by=user_id,
                action=action,
                previous_status=previous_status,
                new_status=new_status,
                remarks=remarks,
                created_at=self._utc_now()
            )
        )


    def list_beneficiaries(
        self,
        current_user: User,
        filters: BeneficiaryFilter,
        approval_only: bool = False
    ) -> BeneficiaryListResponse:

        permissions = self._require_permissions(
            current_user,
            "BENEFICIARY_VIEW"
        )

        if approval_only:

            self._require_permissions(
                current_user,
                "BENEFICIARY_APPROVE"
            )

            filters = filters.model_copy(
                update={"status": "PENDING"}
            )

        records, total_records = (
            self.repository.list_beneficiaries(
                current_user.id,
                filters,
                approval_only
            )
        )

        items = [

            self._build_response(
                beneficiary,
                access,
                permissions,
                current_user.id
            )

            for beneficiary, access in records
        ]

        total_pages = (
            total_records + filters.page_size - 1

        ) // filters.page_size

        return BeneficiaryListResponse(
            items=items,
            total_records=total_records,
            page=filters.page,
            page_size=filters.page_size,
            total_pages=total_pages
        )


    def get_summary(
        self,
        current_user: User
    ) -> BeneficiarySummaryResponse:

        self._require_permissions(
            current_user,
            "BENEFICIARY_VIEW"
        )

        summary = self.repository.get_summary(
            current_user.id
        )

        return BeneficiarySummaryResponse(
            **dict(summary)
        )


    def get_details(
        self,
        current_user: User,
        beneficiary_id: int
    ) -> BeneficiaryResponse:

        permissions = self._require_permissions(
            current_user,
            "BENEFICIARY_VIEW"
        )

        beneficiary, access = (
            self._get_authorized_beneficiary(
                current_user,
                beneficiary_id
            )
        )

        return self._build_response(
            beneficiary,
            access,
            permissions,
            current_user.id
        )


    def get_history(
        self,
        current_user: User,
        beneficiary_id: int
    ) -> list[BeneficiaryActionResponse]:

        self._require_permissions(
            current_user,
            "BENEFICIARY_VIEW"
        )

        self._get_authorized_beneficiary(
            current_user,
            beneficiary_id
        )

        records = self.repository.get_history(
            beneficiary_id
        )

        return [

            BeneficiaryActionResponse(
                id=record.id,
                action=record.action,
                performed_by=record.performer.username,
                previous_status=record.previous_status,
                new_status=record.new_status,
                remarks=record.remarks,
                created_at=record.created_at
            )
            for record in records
        ]


    def create_beneficiary(
        self,
        current_user: User,
        request: BeneficiaryCreateRequest
    ) -> BeneficiaryResponse:

        self._require_permissions(
            current_user,
            "BENEFICIARY_VIEW",
            "BENEFICIARY_CREATE"
        )

        user_id = current_user.id

        try:

            # Verify maker's source-account access.

            access = self.repository.get_source_access(
                user_id,
                request.source_account_id,
                lock=True
            )

            if access is None or not access.can_debit:

                raise ResourceNotFoundError(
                    "Source account unavailable"
                )

            # Resolve destination without exposing
            # its full account information.

            destination = (
                self.repository.get_destination_account(
                    request.destination_account_number
                )
            )

            if destination is None:

                raise BusinessValidationError(
                    "Destination account unavailable"
                )

            destination_id = destination.id

            if request.source_account_id == destination_id:

                raise BusinessValidationError(
                    "Source and destination accounts "
                    "must be different"
                )

            # Lock accounts in a consistent order.

            locked_accounts = {}

            for account_id in sorted([

                request.source_account_id,

                destination_id

            ]):

                locked_accounts[account_id] = (
                    self.repository.get_account_by_id(
                        account_id,
                        lock=True
                    )
                )

            source = locked_accounts[
                request.source_account_id
            ]

            destination = locked_accounts[
                destination_id
            ]

            if source is None or source.status != "ACTIVE":

                raise BusinessValidationError(
                    "Source account unavailable"
                )

            if (
                destination is None

                or destination.status != "ACTIVE"

                or destination.account_number
                != request.destination_account_number

                or source.currency != destination.currency
            ):

                raise BusinessValidationError(
                    "Destination account unavailable"
                )

            # Check for duplicate beneficiary.

            existing = self.repository.find_duplicate(

                source.id,

                destination.id

            )

            if existing is not None:

                raise ConflictError(
                    "Beneficiary already exists "
                    "for this source account"
                )

            # Create the pending beneficiary.

            beneficiary = Beneficiary(
                source_account_id=source.id,
                destination_account_id=destination.id,
                beneficiary_name=(
                    destination.account_title
                ),
                nickname=request.nickname,
                status="PENDING",
                created_by=user_id,
                created_at=self._utc_now()
            )

            self.repository.add_beneficiary(
                beneficiary
            )

            beneficiary_id = beneficiary.id

            # Record registration history.

            self._add_action(
                beneficiary_id=beneficiary_id,
                user_id=user_id,
                action="CREATED",
                previous_status=None,
                new_status="PENDING",
                remarks="Beneficiary registration"
            )

            # Beneficiary and action history are
            # committed together.

            self.db.commit()

        except IntegrityError as error:

            self.db.rollback()

            message = str(error.orig).lower()

            if "uq_beneficiary_account_pair" in message:

                raise ConflictError(

                    "Beneficiary already exists "
                    "for this source account"

                ) from error

            raise

        except Exception:

            self.db.rollback()

            raise

        return self.get_details(

            current_user,

            beneficiary_id

        )


    def _change_status(
        self,
        current_user: User,
        beneficiary_id: int,
        required_permission: str,
        expected_status: str,
        new_status: str,
        action: str,
        remarks: str | None
    ) -> BeneficiaryResponse:

        self._require_permissions(

            current_user,

            "BENEFICIARY_VIEW",

            required_permission

        )

        user_id = current_user.id

        try:

            # Verify resource visibility before
            # acquiring an exclusive update lock.

            beneficiary, _ = (

                self._get_authorized_beneficiary(

                    current_user,

                    beneficiary_id

                )

            )

            source_account_id = (
                beneficiary.source_account_id
            )

            # Verify and lock current source access.

            access = self.repository.get_source_access(

                user_id,

                source_account_id,

                lock=True

            )

            if access is None:

                raise ResourceNotFoundError(
                    "Beneficiary not found"
                )

            if not access.can_approve:

                raise AuthorizationError(
                    "Source account approval "
                    "permission denied"
                )

            # Lock and reload beneficiary state.

            beneficiary = (

                self.repository.get_locked_beneficiary(

                    beneficiary_id

                )

            )

            if (

                beneficiary is None

                or beneficiary.source_account_id
                != source_account_id

            ):

                raise ResourceNotFoundError(
                    "Beneficiary not found"
                )

            # Maker cannot review their own record.

            if beneficiary.created_by == user_id:

                raise AuthorizationError(
                    "Self-authorization is not permitted"
                )

            # Validate current status after
            # acquiring the database lock.

            if beneficiary.status != expected_status:

                raise ConflictError(
                    "Beneficiary is no longer "
                    "eligible for this operation"
                )

            # Approval requires active source
            # and destination accounts.

            if new_status == "ACTIVE":

                accounts = {}

                for account_id in sorted([

                    beneficiary.source_account_id,

                    beneficiary.destination_account_id

                ]):

                    accounts[account_id] = (

                        self.repository.get_account_by_id(

                            account_id,

                            lock=True

                        )

                    )

                source = accounts[
                    beneficiary.source_account_id
                ]

                destination = accounts[
                    beneficiary.destination_account_id
                ]

                if (

                    source is None

                    or destination is None

                    or source.status != "ACTIVE"

                    or destination.status != "ACTIVE"

                    or source.currency != destination.currency

                ):

                    raise BusinessValidationError(
                        "Beneficiary accounts are unavailable"
                    )

            previous_status = beneficiary.status

            now = self._utc_now()

            beneficiary.status = new_status

            beneficiary.updated_at = now

            # Preserve original approval information
            # when deactivating an approved beneficiary.

            if new_status in ("ACTIVE", "REJECTED"):

                beneficiary.reviewed_by = user_id

                beneficiary.reviewed_at = now

                beneficiary.review_remarks = remarks

            # Record who performed this transition.

            self._add_action(

                beneficiary_id=beneficiary.id,

                user_id=user_id,

                action=action,

                previous_status=previous_status,

                new_status=new_status,

                remarks=remarks

            )

            self.db.commit()

        except Exception:

            self.db.rollback()

            raise

        return self.get_details(

            current_user,

            beneficiary_id

        )


    def approve_beneficiary(
        self,
        current_user: User,
        beneficiary_id: int,
        remarks: str | None
    ):

        return self._change_status(

            current_user=current_user,

            beneficiary_id=beneficiary_id,

            required_permission="BENEFICIARY_APPROVE",

            expected_status="PENDING",

            new_status="ACTIVE",

            action="APPROVED",

            remarks=remarks

        )


    def reject_beneficiary(
        self,
        current_user: User,
        beneficiary_id: int,
        remarks: str
    ):

        if not remarks.strip():

            raise BusinessValidationError(
                "Rejection remarks are required"
            )

        return self._change_status(

            current_user=current_user,

            beneficiary_id=beneficiary_id,

            required_permission="BENEFICIARY_REJECT",

            expected_status="PENDING",

            new_status="REJECTED",

            action="REJECTED",

            remarks=remarks.strip()

        )


    def deactivate_beneficiary(
        self,
        current_user: User,
        beneficiary_id: int,
        remarks: str
    ):

        if not remarks.strip():

            raise BusinessValidationError(
                "Deactivation remarks are required"
            )

        return self._change_status(

            current_user=current_user,

            beneficiary_id=beneficiary_id,

            required_permission="BENEFICIARY_DEACTIVATE",

            expected_status="ACTIVE",

            new_status="INACTIVE",

            action="DEACTIVATED",

            remarks=remarks.strip()

        )