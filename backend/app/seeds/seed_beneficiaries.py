from datetime import datetime, timezone

from sqlalchemy import select

from app.core.config import settings

from app.db.session import SessionLocal

from app.models import (
    User,
    Account,
    UserAccountAccess,
    Beneficiary,
    BeneficiaryAction
)


BENEFICIARIES = [

    (
        "DEMO-100001",
        "DEMO-100003",
        "Demo Supplier A",
        "ACTIVE"
    ),

    (
        "DEMO-100001",
        "DEMO-100004",
        "Demo Supplier B",
        "ACTIVE"
    ),

    (
        "DEMO-100002",
        "DEMO-100003",
        "Demo Services",
        "PENDING"
    ),

]


def get_utc_now():

    return datetime.now(
        timezone.utc
    ).replace(tzinfo=None)


def seed_beneficiaries():

    if settings.APP_ENV != "development":

        raise RuntimeError(
            "Beneficiary seeding is restricted "
            "to development environments."
        )


    with SessionLocal() as db:

        try:

            maker = db.scalar(

                select(User).where(
                    User.username == "maker"
                )

            )

            checker = db.scalar(

                select(User).where(
                    User.username == "checker"
                )

            )


            if maker is None or checker is None:

                raise ValueError(
                    "Required demo users are missing"
                )


            if maker.id == checker.id:

                raise ValueError(
                    "Maker and checker must be different"
                )


            configured = 0

            created = 0


            for (
                source_number,
                destination_number,
                nickname,
                status
            ) in BENEFICIARIES:


                # Retrieve source account.

                source = db.scalar(

                    select(Account).where(

                        Account.account_number
                        == source_number

                    )

                )


                # Retrieve destination account.

                destination = db.scalar(

                    select(Account).where(

                        Account.account_number
                        == destination_number

                    )

                )


                if source is None or destination is None:

                    raise ValueError(
                        "Required demo account is missing"
                    )


                if source.id == destination.id:

                    raise ValueError(
                        "Source and destination "
                        "accounts must be different"
                    )


                # Preserve existing beneficiary records.

                existing = db.scalar(

                    select(Beneficiary).where(

                        Beneficiary.source_account_id
                        == source.id,

                        Beneficiary.destination_account_id
                        == destination.id

                    )

                )


                if existing is not None:

                    configured += 1

                    continue


                # Check account status.

                if (
                    source.status != "ACTIVE"
                    or destination.status != "ACTIVE"
                ):

                    raise ValueError(
                        "Demo accounts must be active"
                    )


                # Verify maker source-account privileges.

                maker_access = db.get(

                    UserAccountAccess,

                    (maker.id, source.id)

                )


                if (
                    maker_access is None
                    or not maker_access.is_active
                    or not maker_access.can_view
                    or not maker_access.can_debit
                ):

                    raise ValueError(
                        "Maker lacks source-account access"
                    )


                # Verify checker source-account privileges
                # for seeded approved beneficiaries.

                if status == "ACTIVE":

                    checker_access = db.get(

                        UserAccountAccess,

                        (checker.id, source.id)

                    )


                    if (
                        checker_access is None
                        or not checker_access.is_active
                        or not checker_access.can_view
                        or not checker_access.can_approve
                    ):

                        raise ValueError(
                            "Checker lacks approval access"
                        )


                now = get_utc_now()


                beneficiary = Beneficiary(

                    source_account_id=source.id,

                    destination_account_id=destination.id,

                    beneficiary_name=destination.account_title,

                    nickname=nickname,

                    status="PENDING",

                    created_by=maker.id,

                    created_at=now

                )


                db.add(beneficiary)

                db.flush()


                # Simulated registration history.

                db.add(

                    BeneficiaryAction(

                        beneficiary_id=beneficiary.id,

                        performed_by=maker.id,

                        action="CREATED",

                        previous_status=None,

                        new_status="PENDING",

                        remarks=(
                            "Seeded demonstration registration"
                        ),

                        created_at=now

                    )

                )


                # Simulated approval history.

                if status == "ACTIVE":

                    beneficiary.status = "ACTIVE"

                    beneficiary.reviewed_by = checker.id

                    beneficiary.reviewed_at = now

                    beneficiary.updated_at = now

                    beneficiary.review_remarks = (
                        "Seeded demonstration approval"
                    )


                    db.add(

                        BeneficiaryAction(

                            beneficiary_id=beneficiary.id,

                            performed_by=checker.id,

                            action="APPROVED",

                            previous_status="PENDING",

                            new_status="ACTIVE",

                            remarks=(
                                "Seeded demonstration approval"
                            ),

                            created_at=now

                        )

                    )


                configured += 1

                created += 1


                print(

                    f"Beneficiary created: "

                    f"{source_number} -> "

                    f"{destination_number} "

                    f"[{status}]"

                )


            db.commit()


            print("-" * 50)

            print("Beneficiary seeding completed!")

            print(f"Configured beneficiaries: {configured}")

            print(f"New beneficiaries: {created}")


        except Exception:

            db.rollback()

            print("Beneficiary seeding failed!")

            raise


if __name__ == "__main__":

    seed_beneficiaries()