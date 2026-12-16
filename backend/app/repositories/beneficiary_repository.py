from sqlalchemy import (
    select,
    func,
    case,
    or_,
    true
)

from sqlalchemy.orm import (
    Session,
    selectinload,
    aliased
)

from app.models import (
    Account,
    Beneficiary,
    BeneficiaryAction,
    UserAccountAccess
)

from app.schemas.beneficiary import BeneficiaryFilter


class BeneficiaryRepository:

    def __init__(self, db: Session):

        self.db = db


    def _authorized_query(
        self,
        user_id: int,
        approval_only: bool = False
    ):

        statement = (

            select(
                Beneficiary,
                UserAccountAccess
            )

            .join(
                UserAccountAccess,
                UserAccountAccess.account_id
                == Beneficiary.source_account_id
            )

            .where(
                UserAccountAccess.user_id == user_id,
                UserAccountAccess.is_active == true(),
                UserAccountAccess.can_view == true()
            )

        )

        if approval_only:

            statement = statement.where(
                UserAccountAccess.can_approve == true(),
                Beneficiary.created_by != user_id
            )

        return statement


    def _load_relationships(self, statement):

        return statement.options(

            selectinload(
                Beneficiary.source_account
            ),

            selectinload(
                Beneficiary.destination_account
            ),

            selectinload(
                Beneficiary.creator
            ),

            selectinload(
                Beneficiary.reviewer
            )

        )


    def list_beneficiaries(
        self,
        user_id: int,
        filters: BeneficiaryFilter,
        approval_only: bool = False
    ):

        statement = self._authorized_query(
            user_id,
            approval_only
        )

        if filters.source_account_id is not None:

            statement = statement.where(
                Beneficiary.source_account_id
                == filters.source_account_id
            )

        if filters.status:

            statement = statement.where(
                Beneficiary.status == filters.status
            )

        if filters.search and filters.search.strip():

            search = filters.search.strip()

            destination = aliased(Account)

            statement = statement.join(
                destination,
                destination.id
                == Beneficiary.destination_account_id
            )

            statement = statement.where(

                or_(
                    Beneficiary.beneficiary_name.contains(
                        search,
                        autoescape=True
                    ),

                    Beneficiary.nickname.contains(
                        search,
                        autoescape=True
                    ),

                    destination.account_number.contains(
                        search,
                        autoescape=True
                    )
                )

            )

        total_records = self.db.scalar(

            select(func.count()).select_from(
                statement.subquery()
            )

        ) or 0

        offset = (
            filters.page - 1
        ) * filters.page_size

        statement = (

            self._load_relationships(statement)

            .order_by(Beneficiary.id.desc())

            .offset(offset)

            .limit(filters.page_size)

        )

        records = self.db.execute(
            statement
        ).all()

        return records, total_records


    def get_by_id(
        self,
        user_id: int,
        beneficiary_id: int
    ):

        statement = (

            self._authorized_query(user_id)

            .where(
                Beneficiary.id == beneficiary_id
            )

        )

        statement = self._load_relationships(
            statement
        )

        return self.db.execute(
            statement
        ).one_or_none()


    def get_locked_beneficiary(
        self,
        beneficiary_id: int
    ):

        statement = (

            select(Beneficiary)

            .where(
                Beneficiary.id == beneficiary_id
            )

            .with_hint(
                Beneficiary,
                "WITH (UPDLOCK, HOLDLOCK)",
                dialect_name="mssql"
            )

            .execution_options(
                populate_existing=True
            )

        )

        return self.db.scalar(statement)


    def get_source_access(
        self,
        user_id: int,
        account_id: int,
        lock: bool = False
    ):

        statement = (

            select(UserAccountAccess)

            .where(
                UserAccountAccess.user_id == user_id,

                UserAccountAccess.account_id
                == account_id,

                UserAccountAccess.is_active == true(),

                UserAccountAccess.can_view == true()
            )

        )

        if lock:

            statement = statement.with_hint(
                UserAccountAccess,
                "WITH (UPDLOCK, HOLDLOCK)",
                dialect_name="mssql"
            ).execution_options(
                populate_existing=True
            )

        return self.db.scalar(statement)


    def get_account_by_id(
        self,
        account_id: int,
        lock: bool = False
    ):

        statement = select(Account).where(
            Account.id == account_id
        )

        if lock:

            statement = statement.with_hint(
                Account,
                "WITH (UPDLOCK, HOLDLOCK)",
                dialect_name="mssql"
            ).execution_options(
                populate_existing=True
            )

        return self.db.scalar(statement)


    def get_destination_account(
        self,
        account_number: str
    ):

        return self.db.scalar(

            select(Account).where(

                Account.account_number
                == account_number

            )

        )


    def find_duplicate(
        self,
        source_account_id: int,
        destination_account_id: int
    ):

        statement = select(Beneficiary).where(

            Beneficiary.source_account_id
            == source_account_id,

            Beneficiary.destination_account_id
            == destination_account_id

        )

        return self.db.scalar(statement)


    def add_beneficiary(
        self,
        beneficiary: Beneficiary
    ):

        self.db.add(beneficiary)

        self.db.flush()

        return beneficiary


    def add_action(
        self,
        action: BeneficiaryAction
    ):

        self.db.add(action)


    def get_history(
        self,
        beneficiary_id: int
    ):

        statement = (

            select(BeneficiaryAction)

            .options(
                selectinload(
                    BeneficiaryAction.performer
                )
            )

            .where(
                BeneficiaryAction.beneficiary_id
                == beneficiary_id
            )

            .order_by(BeneficiaryAction.id)

        )

        return self.db.scalars(
            statement
        ).all()


    def get_summary(
        self,
        user_id: int
    ):

        authorized = (

            self._authorized_query(user_id)

            .with_only_columns(
                Beneficiary.id,
                Beneficiary.status
            )

            .subquery()

        )

        statement = select(

            func.count(
                authorized.c.id
            ).label("total_beneficiaries"),

            func.coalesce(
                func.sum(
                    case(
                        (authorized.c.status == "ACTIVE", 1),
                        else_=0
                    )
                ),
                0
            ).label("active_beneficiaries"),

            func.coalesce(
                func.sum(
                    case(
                        (authorized.c.status == "PENDING", 1),
                        else_=0
                    )
                ),
                0
            ).label("pending_beneficiaries"),

            func.coalesce(
                func.sum(
                    case(
                        (authorized.c.status == "REJECTED", 1),
                        else_=0
                    )
                ),
                0
            ).label("rejected_beneficiaries"),

            func.coalesce(
                func.sum(
                    case(
                        (authorized.c.status == "INACTIVE", 1),
                        else_=0
                    )
                ),
                0
            ).label("inactive_beneficiaries")

        )

        return self.db.execute(
            statement
        ).mappings().one()