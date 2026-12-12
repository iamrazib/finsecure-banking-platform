from sqlalchemy import select

from sqlalchemy.orm import (
    Session,
    selectinload
)

from app.models import User, Role


class UserRepository:

    def __init__(self, db: Session):

        self.db = db


    def base_query(self):

        return select(User).options(
            selectinload(User.roles)
            .selectinload(Role.permissions)
        )


    def get_by_id(
        self,
        user_id: int,
        lock_for_update: bool = False
    ) -> User | None:

        statement = self.base_query().where(
            User.id == user_id
        )

        if lock_for_update:

            statement = statement.with_hint(
                User,
                "WITH (UPDLOCK, ROWLOCK)",
                dialect_name="mssql"
            ).execution_options(
                populate_existing=True
            )

        return self.db.scalar(statement)


    def get_by_username(
        self,
        username: str,
        lock_for_update: bool = False
    ) -> User | None:

        statement = self.base_query().where(
            User.username == username
        )

        if lock_for_update:

            statement = statement.with_hint(
                User,
                "WITH (UPDLOCK, ROWLOCK)",
                dialect_name="mssql"
            ).execution_options(
                populate_existing=True
            )

        return self.db.scalar(statement)


    def get_by_email(
        self,
        email: str
    ) -> User | None:

        statement = select(User).where(
            User.email == email
        )

        return self.db.scalar(statement)


    def create(self, user: User) -> User:

        self.db.add(user)

        self.db.flush()

        return user


    def get_roles(self, user: User) -> list[str]:

        return sorted({

            role.name

            for role in user.roles

            if role.is_active
        })


    def get_permissions(
        self,
        user: User
    ) -> list[str]:

        permissions = {

            permission.code

            for role in user.roles

            if role.is_active

            for permission in role.permissions

            if permission.is_active

        }

        return sorted(permissions)