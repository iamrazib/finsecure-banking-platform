from decimal import Decimal

from sqlalchemy import select

from app.core.config import settings

from app.db.session import SessionLocal

from app.models import (
    User,
    Customer,
    Account,
    UserAccountAccess,
    TransactionLimit
)


CUSTOMERS = [

    (
        "CIF-DEMO-001",
        "Demo Trading Ltd.",
        "CORPORATE",
        "trading@example.com"
    ),

    (
        "CIF-DEMO-002",
        "Demo Services Ltd.",
        "CORPORATE",
        "services@example.com"
    ),

    (
        "CIF-DEMO-003",
        "Demo Individual Customer",
        "INDIVIDUAL",
        "individual@example.com"
    ),

]


ACCOUNTS = [

    (
        "DEMO-100001",
        "CIF-DEMO-001",
        "Demo Trading Ltd.",
        "CURRENT",
        "2500000.00"
    ),

    (
        "DEMO-100002",
        "CIF-DEMO-001",
        "Demo Trading Ltd.",
        "CURRENT",
        "1000000.00"
    ),

    (
        "DEMO-100003",
        "CIF-DEMO-002",
        "Demo Services Ltd.",
        "SAVINGS",
        "550000.00"
    ),

    (
        "DEMO-100004",
        "CIF-DEMO-003",
        "Demo Individual Customer",
        "SAVINGS",
        "300000.00"
    ),

]


def seed_accounts():

    if settings.APP_ENV != "development":

        raise RuntimeError(
            "Demo account seeding is restricted "
            "to development environments."
        )


    with SessionLocal() as db:

        try:

            customers = {}
            accounts = {}
            users = {}

            # Verify demonstration users

            for username in [
                "admin",
                "maker",
                "checker",
                "auditor"
            ]:

                user = db.scalar(

                    select(User).where(
                        User.username == username
                    )

                )

                if user is None:

                    raise ValueError(
                        f"Required user missing: {username}"
                    )

                users[username] = user


            # Create customers

            for (
                number,
                name,
                customer_type,
                email
            ) in CUSTOMERS:

                customer = db.scalar(

                    select(Customer).where(

                        Customer.customer_number == number

                    )

                )

                if customer is None:

                    customer = Customer(

                        customer_number=number,

                        full_name=name,

                        customer_type=customer_type,

                        email=email,

                        address="Fictional demo address",

                        status="ACTIVE"

                    )

                    db.add(customer)

                    print(f"Customer created: {number}")

                customers[number] = customer


            db.flush()


            # Create accounts

            for (
                number,
                customer_number,
                title,
                account_type,
                balance
            ) in ACCOUNTS:

                account = db.scalar(

                    select(Account).where(

                        Account.account_number == number

                    )

                )

                if account is None:

                    account = Account(

                        customer_id=(
                            customers[customer_number].id
                        ),

                        account_number=number,

                        account_title=title,

                        account_type=account_type,

                        branch_code="001",

                        branch_name="Demo Main Branch",

                        currency="BDT",

                        balance=Decimal(balance),

                        hold_amount=Decimal("0.00"),

                        status="ACTIVE"

                    )

                    db.add(account)

                    print(f"Account created: {number}")

                accounts[number] = account


            db.flush()


            # Create transaction limits

            for account in accounts.values():

                limit = db.scalar(

                    select(TransactionLimit).where(

                        TransactionLimit.account_id
                        == account.id

                    )

                )

                if limit is None:

                    limit = TransactionLimit(

                        account_id=account.id,

                        per_transaction_limit=Decimal(
                            "500000.00"
                        ),

                        daily_limit=Decimal(
                            "1500000.00"
                        ),

                        is_active=True

                    )

                    db.add(limit)

                    print(
                        "Transaction limit created: "
                        f"{account.account_number}"
                    )


            # Assign account-level privileges

            configured_mappings = 0


            for username, user in users.items():

                for number, account in accounts.items():

                    # Restricted account for maker/checker

                    if (

                        number == "DEMO-100004"

                        and username in ["maker", "checker"]

                    ):

                        continue


                    access = db.get(

                        UserAccountAccess,

                        (user.id, account.id)

                    )


                    if access is None:

                        access = UserAccountAccess(

                            user_id=user.id,

                            account_id=account.id,

                            can_view=True,

                            can_debit=(
                                username == "maker"
                            ),

                            can_approve=(
                                username == "checker"
                            ),

                            is_active=True

                        )

                        db.add(access)

                        print(
                            f"Access assigned: {username}"
                            f" -> {number}"
                        )


                    configured_mappings += 1


            db.commit()


            print("-" * 50)

            print("Account seeding completed!")

            print(
                f"Configured customers: {len(customers)}"
            )

            print(
                f"Configured accounts: {len(accounts)}"
            )

            print(
                f"Configured access mappings: "
                f"{configured_mappings}"
            )


        except Exception:

            db.rollback()

            print("Account seeding failed!")

            raise


if __name__ == "__main__":

    seed_accounts()