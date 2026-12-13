from sqlalchemy import select, true

from sqlalchemy.orm import selectinload

from app.db.session import SessionLocal

from app.models import (
    Account,
    User,
    UserAccountAccess
)


def test_account_models():

    with SessionLocal() as db:

        statement = (

            select(Account)

            .options(

                selectinload(Account.customer),

                selectinload(
                    Account.transaction_limit
                )

            )

            .order_by(Account.account_number)

        )


        accounts = db.scalars(statement).all()


        for account in accounts:

            print("=" * 50)

            print(
                "Account Number:",
                account.account_number
            )

            print(
                "Account Title:",
                account.account_title
            )

            print(
                "Customer:",
                account.customer.full_name
            )

            print(
                "Ledger Balance:",
                account.balance
            )

            print(
                "Available Balance:",
                account.available_balance
            )

            print(
                "Currency:",
                account.currency
            )

            print(
                "Account Status:",
                account.status
            )


            if account.transaction_limit:

                print(
                    "Transaction Limit:",
                    account.transaction_limit
                    .per_transaction_limit
                )

                print(
                    "Daily Limit:",
                    account.transaction_limit
                    .daily_limit
                )


        print("=" * 50)

        print("USER ACCOUNT ACCESS VERIFICATION")


        maker = db.scalar(

            select(User).where(
                User.username == "maker"
            )

        )


        if maker is None:

            raise RuntimeError(
                "Maker user was not found"
            )


        statement = (

            select(UserAccountAccess)

            .options(
                selectinload(
                    UserAccountAccess.account
                )
            )

            .where(

                UserAccountAccess.user_id == maker.id,

                UserAccountAccess.is_active == true(),

                UserAccountAccess.can_view == true()

            )

        )


        access_records = db.scalars(
            statement
        ).all()


        for access in access_records:

            print(
                access.account.account_number,
                "| View:", access.can_view,
                "| Debit:", access.can_debit,
                "| Approve:", access.can_approve
            )


        print(
            "Total maker accounts:",
            len(access_records)
        )


        assert len(accounts) == 4

        assert len(access_records) == 3

        assert all(
            access.account.account_number
            != "DEMO-100004"
            for access in access_records
        )

        assert all(
            not access.can_approve
            for access in access_records
        )


        print("=" * 50)

        print("Account model verification successful!")


if __name__ == "__main__":

    test_account_models()