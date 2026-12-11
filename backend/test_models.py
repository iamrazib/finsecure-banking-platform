from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db.session import SessionLocal

from app.models import Role


def test_models():

    with SessionLocal() as db:

        statement = (
            select(Role)
            .options(
                selectinload(Role.permissions)
            )
            .order_by(Role.name)
        )

        roles = db.scalars(statement).all()

        for role in roles:

            print("=" * 40)

            print(f"Role ID: {role.id}")
            print(f"Role Name: {role.name}")

            print("Permissions:")

            for permission in role.permissions:

                print(f"  - {permission.code}")


if __name__ == "__main__":

    test_models()