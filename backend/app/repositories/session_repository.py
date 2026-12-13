from datetime import datetime

from sqlalchemy import select, update, false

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
        session_id: str,
        lock_for_update: bool = False
    ) -> UserSession | None:

        statement = select(UserSession).where(
            UserSession.id == session_id
        )

        if lock_for_update:

            statement = statement.with_hint(
                UserSession,
                "WITH (UPDLOCK, ROWLOCK)",
                dialect_name="mssql"
            ).execution_options(
                populate_existing=True
            )

        return self.db.scalar(statement)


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
            ).execution_options(
                populate_existing=True
            )

        return self.db.scalar(statement)


    def revoke_all_user_sessions(
        self,
        user_id: int,
        revoked_at: datetime,
        reason: str
    ):

        statement = (

            update(UserSession)

            .where(

                UserSession.user_id == user_id,

                UserSession.is_revoked == false()

            )

            .values(

                is_revoked=True,

                revoked_at=revoked_at,

                revoked_reason=reason

            )

        )

        self.db.execute(statement)