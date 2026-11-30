"""
This module contains the AuthRepository class.
"""

from datetime import datetime, timezone

from fastapi import Depends
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.core.models.app_error import AppError, AppErrorEnumType
from src.core.schemas.auth import AuthSchema
from src.db import get_db

db_dependency = Depends(get_db)


class AuthRepository:
    """
    This class contains the methods to interact with the auth table.
    """

    def __init__(self, db: Session):
        self.db = db

    def create_auth(self, auth_schema: AuthSchema) -> None:
        """
        This method creates an auth record.
        """
        try:
            self.db.add(auth_schema)
            self.db.commit()
        except IntegrityError as error:
            self.db.rollback()
            raise AppError(
                "Failed to create auth record", AppErrorEnumType.database
            ) from error

    def get_auth_by_token_hash(self, token_hash: str) -> AuthSchema | None:
        """
        This method returns an auth record by token hash.
        """
        return (
            self.db.query(AuthSchema)
            .filter(
                AuthSchema.token_hash == token_hash,
                AuthSchema.expires_at > datetime.now(timezone.utc).replace(tzinfo=None),
                AuthSchema.revoked_at.is_(None),
            )
            .first()
        )

    def revoke_token(self, auth_id: int) -> None:
        """
        This method revokes a token.
        """
        self.db.query(AuthSchema).filter(AuthSchema.jti == auth_id).update(
            {"revoked_at": datetime.now(timezone.utc).replace(tzinfo=None)}
        )
        self.db.commit()


def get_auth_repository(db: Session = db_dependency) -> AuthRepository:
    """
    This function returns an instance of the AuthRepository class.
    """
    return AuthRepository(db)
