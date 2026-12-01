"""
This module contains the auth service fixture.
"""

from typing import cast
from unittest.mock import MagicMock

import pytest
from pwdlib import PasswordHash

from src.core.repositories.auth import AuthRepository
from src.core.repositories.users import UsersRepository
from src.core.services.auth import AuthService


@pytest.fixture
def auth_service(
    users_repository: MagicMock,
    auth_repository: MagicMock,
    password_hash: PasswordHash,
) -> AuthService:
    """
    This fixture returns an AuthService with repository doubles.
    """
    return AuthService(
        cast(UsersRepository, users_repository),
        cast(AuthRepository, auth_repository),
        password_hash,
    )
