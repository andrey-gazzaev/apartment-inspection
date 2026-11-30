"""
This module contains the UsersRepository class.
"""

from typing import Any

from fastapi import Depends
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.core.models.app_error import AppError, AppErrorEnumType
from src.core.schemas.user import UserSchema
from src.db import get_db

db_dependency = Depends(get_db)


class UsersRepository:
    """
    This class contains the methods to interact with the users table.
    """

    def __init__(self, db: Session):
        self.db = db

    def get_all_users(self) -> list[UserSchema]:
        """
        This method returns all users.
        """
        return self.db.query(UserSchema).all()

    def get_user_by_email(self, email: str) -> UserSchema | None:
        """
        This method returns a user by email.
        """
        return self.db.query(UserSchema).filter(UserSchema.email == email).first()

    def get_user(self, user_id: int) -> UserSchema:
        """
        This method returns a user by id.
        """
        user_schema = (
            self.db.query(UserSchema).filter(UserSchema.user_id == user_id).first()
        )
        if not user_schema:
            raise AppError("User not found", AppErrorEnumType.not_found)
        return user_schema

    def create_user(self, user_schema: UserSchema) -> UserSchema:
        """
        This method creates a new user.
        """

        if self.is_user_exists(user_schema.email):
            raise AppError(
                "User with this email already exists", AppErrorEnumType.conflict
            )

        try:
            self.db.add(user_schema)
            self.db.flush()
            self.db.commit()
            return user_schema
        except IntegrityError as error:
            self.db.rollback()
            raise ValueError(error) from error

    def update_user(self, user_schema: UserSchema) -> UserSchema:
        """
        This method updates a user.
        """
        if self.is_user_exists(user_schema.email):
            raise AppError(
                "User with this email already exists", AppErrorEnumType.conflict
            )

        try:
            self.db.query(UserSchema).filter(
                UserSchema.user_id == user_schema.user_id
            ).update(
                {
                    UserSchema.first_name: user_schema.first_name,
                    UserSchema.last_name: user_schema.last_name,
                    UserSchema.email: user_schema.email,
                }
            )
            self.db.flush()
            self.db.commit()
            return user_schema
        except IntegrityError as error:
            self.db.rollback()
            raise ValueError(error) from error

    def delete_user(self, user_id: int) -> None:
        """
        This method deletes a user by id.
        """
        self.db.query(UserSchema).filter(UserSchema.user_id == user_id).delete()
        self.db.commit()

    def patch_user(self, user_schema: UserSchema) -> UserSchema:
        """
        This method patches a user.
        """
        user = self.get_user(user_schema.user_id)

        if user.email != user_schema.email:
            user_exists = (
                self.db.query(UserSchema)
                .filter(
                    UserSchema.email == user_schema.email
                    and UserSchema.user_id != user_schema.user_id
                )
                .first()
            )

            if user_exists is not None:
                raise AppError(
                    "User with this email already exists", AppErrorEnumType.conflict
                )

        changes: dict[str, Any] = {
            column.name: getattr(user_schema, column.name)
            for column in UserSchema.__table__.columns
            if column.name not in ["user_id", "password_hash"]
        }

        for field, value in changes.items():
            if value is not None:
                setattr(user, field, value)

        try:
            self.db.commit()
            self.db.refresh(user)
            return user_schema
        except IntegrityError as error:
            self.db.rollback()
            raise ValueError(error) from error

    def is_user_exists(self, email: str) -> bool:
        """
        This method checks if a user exists by email.
        """

        return (
            self.db.query(UserSchema).filter(UserSchema.email == email).first()
            is not None
        )


def get_users_repository(db: Session = db_dependency) -> UsersRepository:
    """
    This function returns the users repository.
    """
    return UsersRepository(db)
