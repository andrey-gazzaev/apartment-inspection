"""
This module contains the AuthService class
"""

import hashlib
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends
from pwdlib import PasswordHash
from sqlalchemy.exc import IntegrityError

from src.core.models.app_error import AppError, AppErrorEnumType
from src.core.models.login_data import LoginData
from src.core.models.register_data import RegisterData
from src.core.models.token import Token
from src.core.models.user import User
from src.core.repositories.auth import AuthRepository, get_auth_repository
from src.core.repositories.users import UsersRepository, get_users_repository
from src.core.schemas.auth import AuthSchema
from src.core.schemas.mappers.users_mapper import USER_SCHEMAS_MAPPER
from src.core.schemas.user import UserSchema
from src.password_hash import get_password_hash

jwt_secret = os.getenv("JWT_SECRET")
access_token_expire_minutes = os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")
refresh_token_expire_minutes = os.getenv("REFRESH_TOKEN_EXPIRE_MINUTES")

password_hash_dependency = Depends(get_password_hash)
auth_repository_dependency = Depends(get_auth_repository)
users_repository_dependency = Depends(get_users_repository)


class AuthService:
    """
    AuthService is a service for managing user authentication and authorization.
    """

    def __init__(
        self,
        users_repository: UsersRepository,
        auth_repository: AuthRepository,
        password_hash: PasswordHash,
    ):
        self.users_repository = users_repository
        self.auth_repository = auth_repository
        self.password_hash = password_hash

    def get_profile(self, user_id: int) -> User:
        """
        Get the profile of the current user.
        """
        user_schema = self.users_repository.get_user(user_id)
        if not user_schema:
            raise AppError("User not found", AppErrorEnumType.not_found)

        user = USER_SCHEMAS_MAPPER.map_user_schema_to_user(user_schema)
        return user

    def login(self, login_data: LoginData) -> Token:
        """
        Login the user.
        """
        user_schema = self.users_repository.get_user_by_email(login_data.email)
        if not user_schema or not self.password_hash.verify(
            login_data.password, user_schema.password_hash
        ):
            raise AppError(
                "User or password is not correct", AppErrorEnumType.bad_request
            )

        user = USER_SCHEMAS_MAPPER.map_user_schema_to_user(user_schema)
        return self.get_tokens(user)

    def register(self, register_data: RegisterData) -> Token:
        """
        Register the user.
        """
        password_hash = self.password_hash.hash(register_data.password)
        user_schema = UserSchema(
            first_name=register_data.first_name,
            last_name=register_data.last_name,
            email=register_data.email,
            password_hash=password_hash,
        )
        try:
            new_user_schema = self.users_repository.create_user(user_schema)
        except IntegrityError as error:
            raise AppError(
                "failed to create user", AppErrorEnumType.bad_request
            ) from error

        user = USER_SCHEMAS_MAPPER.map_user_schema_to_user(new_user_schema)

        return self.get_tokens(user)

    def logout(self, refresh_token: str) -> None:
        """
        Logout the user.
        """
        token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
        auth_schema = self.auth_repository.get_auth_by_token_hash(token_hash)
        if not auth_schema:
            raise AppError("Invalid refresh token", AppErrorEnumType.bad_request)

        self.auth_repository.revoke_token(auth_schema.jti)

    def refresh_token(self, refresh_token: str) -> Token:
        """
        Refresh the token.
        """
        token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
        auth_schema = self.auth_repository.get_auth_by_token_hash(token_hash)
        if not auth_schema:
            raise AppError("Invalid refresh token", AppErrorEnumType.bad_request)

        user_schema = self.users_repository.get_user(auth_schema.user_id)
        if not user_schema:
            raise AppError("User not found", AppErrorEnumType.not_found)

        self.auth_repository.revoke_token(auth_schema.jti)
        user = USER_SCHEMAS_MAPPER.map_user_schema_to_user(user_schema)
        return self.get_tokens(user)

    def get_tokens(self, user: User) -> Token:
        """
        Get the tokens for the user.
        """
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        access_token = jwt.encode(
            {
                "sub": str(user.user_id),
                "type": "access",
                "iat": now,
                "exp": now + timedelta(minutes=int(access_token_expire_minutes or 0)),
            },
            (jwt_secret or "").encode("utf-8"),
            algorithm="HS256",
        )

        refresh_token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
        expires_at = (
            datetime.now(timezone.utc)
            + timedelta(minutes=int(refresh_token_expire_minutes or 0))
        ).replace(tzinfo=None)

        auth_schema = AuthSchema(
            user_id=user.user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )

        self.auth_repository.create_auth(auth_schema)

        return Token(
            access_token=access_token,
            refresh_token=refresh_token,
        )


def get_auth_service(
    users_repository: UsersRepository = users_repository_dependency,
    auth_repository: AuthRepository = auth_repository_dependency,
    password_hash: PasswordHash = password_hash_dependency,
) -> AuthService:
    """
    Get the AuthService instance.
    """
    return AuthService(users_repository, auth_repository, password_hash)
