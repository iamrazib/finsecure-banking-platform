from getpass import getpass

from app.db.session import SessionLocal

from app.repositories.user_repository import (
    UserRepository
)

from app.core.security import verify_password


def test_user_password():

    username = input(
        "Enter username: "
    ).strip()

    password = getpass(
        "Enter password: "
    )

    with SessionLocal() as db:

        repository = UserRepository(db)

        user = repository.get_by_username(
            username
        )

        if user is None:

            print("Authentication failed.")

            return

        if not user.is_active or user.is_locked:

            print("Authentication failed.")

            return

        if verify_password(
            password,
            user.password_hash
        ):

            print("Password verification successful!")

            print("Username:", user.username)

            print(
                "Roles:",
                repository.get_roles(user)
            )

        else:

            print("Authentication failed.")


if __name__ == "__main__":

    test_user_password()