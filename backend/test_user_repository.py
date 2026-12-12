from app.db.session import SessionLocal

from app.repositories.user_repository import (
    UserRepository
)


def test_repository():

    with SessionLocal() as db:

        repository = UserRepository(db)

        usernames = [
            "admin",
            "maker",
            "checker",
            "auditor"
        ]

        for username in usernames:

            user = repository.get_by_username(
                username
            )

            if user is None:

                print(
                    f"User not found: {username}"
                )

                continue

            print("=" * 45)

            print("Username:", user.username)

            print("Full name:", user.full_name)

            print(
                "Roles:",
                repository.get_roles(user)
            )

            print(
                "Permissions:",
                repository.get_permissions(user)
            )


if __name__ == "__main__":

    test_repository()