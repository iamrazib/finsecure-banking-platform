from sqlalchemy import select, func, true

from sqlalchemy.orm import selectinload

from app.db.session import SessionLocal

from app.models import (
    User,
    UserAccountAccess,
    Beneficiary,
    BeneficiaryAction
)


def test_beneficiary_models():

    with SessionLocal() as db:

        statement = (

            select(Beneficiary)

            .options(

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
                ),

                selectinload(
                    Beneficiary.actions
                ).selectinload(
                    BeneficiaryAction.performer
                )

            )

            .order_by(Beneficiary.id)

        )


        beneficiaries = db.scalars(
            statement
        ).all()


        for beneficiary in beneficiaries:

            print("=" * 50)

            print(
                "Beneficiary ID:",
                beneficiary.id
            )

            print(
                "Beneficiary Name:",
                beneficiary.beneficiary_name
            )

            print(
                "Nickname:",
                beneficiary.nickname
            )

            print(
                "Source Account:",
                beneficiary.source_account.account_number
            )

            print(
                "Destination Account:",
                beneficiary.destination_account.account_number
            )

            print(
                "Status:",
                beneficiary.status
            )

            print(
                "Created By:",
                beneficiary.creator.username
            )

            print(
                "Reviewed By:",
                beneficiary.reviewer.username
                if beneficiary.reviewer
                else "Not reviewed"
            )

            print("ACTION HISTORY")

            for action in sorted(
                beneficiary.actions,
                key=lambda item: item.id
            ):

                print(

                    action.action,

                    "| Performed By:",

                    action.performer.username,

                    "| New Status:",

                    action.new_status

                )


            assert (
                beneficiary.source_account_id
                != beneficiary.destination_account_id
            )


            if beneficiary.status == "ACTIVE":

                assert beneficiary.reviewed_by is not None

                assert (
                    beneficiary.created_by
                    != beneficiary.reviewed_by
                )


        print("=" * 50)

        print("MAKER BENEFICIARY ACCESS VERIFICATION")


        maker = db.scalar(

            select(User).where(
                User.username == "maker"
            )

        )


        assert maker is not None


        statement = (

            select(Beneficiary)

            .join(

                UserAccountAccess,

                UserAccountAccess.account_id
                == Beneficiary.source_account_id

            )

            .where(

                UserAccountAccess.user_id == maker.id,

                UserAccountAccess.is_active == true(),

                UserAccountAccess.can_view == true()

            )

        )


        maker_beneficiaries = db.scalars(
            statement
        ).all()


        for beneficiary in maker_beneficiaries:

            print(

                beneficiary.nickname,

                "| Status:",

                beneficiary.status

            )


        total_actions = db.scalar(

            select(
                func.count(BeneficiaryAction.id)
            )

        )


        active_count = sum(

            beneficiary.status == "ACTIVE"

            for beneficiary in beneficiaries

        )


        pending_count = sum(

            beneficiary.status == "PENDING"

            for beneficiary in beneficiaries

        )


        assert len(beneficiaries) == 3

        assert len(maker_beneficiaries) == 3

        assert active_count == 2

        assert pending_count == 1

        assert total_actions == 5


        print("=" * 50)

        print(
            "Total Beneficiaries:",
            len(beneficiaries)
        )

        print(
            "Active Beneficiaries:",
            active_count
        )

        print(
            "Pending Beneficiaries:",
            pending_count
        )

        print(
            "Total Action Records:",
            total_actions
        )

        print(
            "Maker Authorized Beneficiaries:",
            len(maker_beneficiaries)
        )

        print("=" * 50)

        print(
            "Beneficiary model verification successful!"
        )


if __name__ == "__main__":

    test_beneficiary_models()