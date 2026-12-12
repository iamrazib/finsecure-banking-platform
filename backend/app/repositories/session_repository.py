from sqlalchemy import select

from sqlalchemy.orm import Session

from app.models import UserSession


class SessionRepository:

    def __init__(self, db: Session):

        self.db = db


    def create(
        self,
        user_session: UserSession
    ) -> UserSession:

        self.db.add(user_session)

        self.db.flush()

        return user_session


    def get_by_id(
        self,
        session_id: str
    ) -> UserSession | None:

        return self.db.get(
            UserSession,
            session_id
        )


    def get_by_refresh_token_hash(
        self,
        token_hash: str,
        lock_for_update: bool = False
    ) -> UserSession | None:

        statement = select(UserSession).where(

            UserSession.refresh_token_hash
            == token_hash

        )

        if lock_for_update:

            statement = statement.with_hint(
                UserSession,
                "WITH (UPDLOCK, ROWLOCK)",
                dialect_name="mssql"
            )

        return self.db.scalar(statement)