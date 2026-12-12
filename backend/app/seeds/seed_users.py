from getpass import getpass
from sqlalchemy import select
from app.db.session import SessionLocal
from app.models import User, Role
from app.core.config import settings
from app.core.security import hash_password


DEMO_USERS = [

    (
        "admin",
        "System Administrator",
        "admin@example.com",
        "ADMIN"
    ),

    (
        "maker",
        "Transaction Initiator",
        "maker@example.com",
        "MAKER"
    ),

    (
        "checker",
        "Transaction Authorizer",
        "checker@example.com",
        "CHECKER"
    ),

    (
        "auditor",
        "Compliance Auditor",
        "auditor@example.com",
        "AUDITOR"
    )

]


def read_password(username: str) -> str:

    while True:

        password = getpass(
            f"Enter password for {username}: "
        )

        confirm_password = getpass(
            "Confirm password: "
        )

        if len(password) < 12 or len(password) > 128:

            print(
                "Password must contain "
                "12 to 128 characters."
            )

            continue

        if password != confirm_password:

            print("Passwords do not match.")

            continue

        return password


def seed_users():

    if settings.APP_ENV != "development":

        raise RuntimeError(
            "Demo users can only be seeded "
            "in development environments."
        )

    with SessionLocal() as db:

        try:

            for (
                username,
                full_name,
                email,
                role_name
            ) in DEMO_USERS:

                existing_user = db.scalar(

                    select(User).where(
                        User.username == username
                    )

                )

                if existing_user is not None:

                    print(
                        f"User already exists: "
                        f"{username}"
                    )

                    continue

                role = db.scalar(

                    select(Role).where(
                        Role.name == role_name
                    )

                )

                if role is None or not role.is_active:

                    raise ValueError(
                        f"Active role not found: "
                        f"{role_name}"
                    )

                password = read_password(username)

                user = User(

                    username=username,

                    full_name=full_name,

                    email=email,

                    password_hash=hash_password(
                        password
                    ),

                    is_active=True,

                    is_locked=False,

                    failed_login_attempts=0

                )

                user.roles.append(role)

                db.add(user)

                db.flush()

                print(
                    f"User prepared: {username}"
                    f" | Role: {role_name}"
                )

            db.commit()

            print("-" * 45)

            print("User seeding completed!")


        except Exception:

            db.rollback()

            print("User seeding failed!")

            raise


if __name__ == "__main__":

    seed_users()