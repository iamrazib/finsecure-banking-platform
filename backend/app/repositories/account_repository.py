from sqlalchemy import (
    select,
    func,
    case,
    or_,
    true
)

from sqlalchemy.orm import (
    Session,
    selectinload
)

from app.models import (
    Account,
    UserAccountAccess
)

from app.schemas.account import AccountFilter


class AccountRepository:

    def __init__(self, db: Session):

        self.db = db


    def _authorized_query(self, user_id: int):

        return (
            select(Account, UserAccountAccess)
            .join(
                UserAccountAccess,
                UserAccountAccess.account_id
                == Account.id
            )
            .where(
                UserAccountAccess.user_id == user_id,
                UserAccountAccess.is_active == true(),
                UserAccountAccess.can_view == true()
            )
        )


    def _apply_filters(
        self,
        statement,
        filters: AccountFilter
    ):

        if filters.search:

            search = filters.search.strip()

            if search:

                statement = statement.where(

                    or_(

                        Account.account_number.contains(
                            search,
                            autoescape=True
                        ),
                        Account.account_title.contains(
                            search,
                            autoescape=True
                        )
                    )
                )


        if filters.account_type:
            statement = statement.where(
                Account.account_type
                == filters.account_type
            )

        if filters.status:
            statement = statement.where(
                Account.status == filters.status
            )

        return statement


    def get_accounts(
        self,
        user_id: int,
        filters: AccountFilter
    ):

        statement = self._authorized_query(user_id)

        statement = self._apply_filters(
            statement,
            filters
        )


        # Count authorized and filtered records.

        count_statement = select(
            func.count()
        ).select_from(
            statement.subquery()
        )


        total_records = self.db.scalar(
            count_statement
        ) or 0


        # Calculate pagination offset.

        offset = (
            filters.page - 1
        ) * filters.page_size


        statement = (
            statement
            .order_by(Account.id)
            .offset(offset)
            .limit(filters.page_size)
        )


        records = self.db.execute(
            statement
        ).all()


        return records, total_records


    def get_account_by_id(
        self,
        user_id: int,
        account_id: int
    ):

        statement = (
            self._authorized_query(user_id)
            .options(
                selectinload(Account.customer),
                selectinload(
                    Account.transaction_limit
                )
            )
            .where(Account.id == account_id)
        )

        return self.db.execute(
            statement
        ).one_or_none()


    def get_account_summary(
        self,
        user_id: int
    ):

        statement = (
            select(
                func.count(
                    Account.id
                ).label("total_accounts"),

                func.coalesce(
                    func.sum(
                        case(
                            (Account.status == "ACTIVE", 1),
                            else_=0
                        )
                    ),  0

                ).label("active_accounts"),


                func.coalesce(
                    func.sum(
                        case(
                            (Account.status == "DORMANT", 1),
                            else_=0
                        )
                    ),
                    0

                ).label("dormant_accounts"),


                func.coalesce(
                    func.sum(
                        case(
                            (Account.status == "BLOCKED", 1),
                            else_=0
                        )
                    ),
                    0

                ).label("blocked_accounts"),


                func.coalesce(
                    func.sum(
                        case(
                            (Account.status == "CLOSED", 1),
                            else_=0
                        )
                    ),
                    0

                ).label("closed_accounts"),


                func.coalesce(
                    func.sum(Account.balance),
                    0

                ).label("total_ledger_balance"),


                func.coalesce(
                    func.sum(Account.hold_amount),
                    0
                ).label("total_hold_amount"),


                func.coalesce(
                    func.sum(
                        Account.balance
                        - Account.hold_amount
                    ),
                    0
                ).label("total_available_balance")
            )


            .select_from(Account)

            .join(
                UserAccountAccess,
                UserAccountAccess.account_id
                == Account.id
            )
            .where(
                UserAccountAccess.user_id == user_id,
                UserAccountAccess.can_view == true(),
                UserAccountAccess.is_active == true()
            )
        )


        return self.db.execute(
            statement
        ).mappings().one()