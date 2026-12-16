from getpass import getpass

from sqlalchemy import select

from app.core.config import settings
from app.db.session import SessionLocal
from app.models import User
from app.core.security import hash_password


ALLOWED_USERS = {
    "admin",
    "maker",
    "checker",
    "auditor"
}


def reset_demo_password():

    if settings.APP_ENV != "development":

        raise RuntimeError(
            "Password reset is restricted "
            "to development environments."
        )

    username = input(
        "Enter demo username: "
    ).strip().lower()

    if username not in ALLOWED_USERS:

        print("Invalid demonstration username.")

        return

    password = getpass(
        "Enter new password: "
    )

    confirm_password = getpass(
        "Confirm new password: "
    )

    if password != confirm_password:

        print("Passwords do not match.")

        return

    if len(password) < 12:

        print(
            "Password must contain "
            "at least 12 characters."
        )

        return

    with SessionLocal() as db:

        try:

            user = db.scalar(

                select(User).where(
                    User.username == username
                )

            )

            if user is None:

                print("User not found.")

                return

            user.password_hash = hash_password(
                password
            )

            db.commit()

            print("-" * 45)

            print("Password reset successful!")

            print(f"Username: {username}")

            print("-" * 45)

        except Exception:

            db.rollback()

            print("Password reset failed!")

            raise


if __name__ == "__main__":

    reset_demo_password()