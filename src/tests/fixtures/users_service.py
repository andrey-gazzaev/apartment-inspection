"""
This module contains the users service fixture.
"""

from typing import cast
from unittest.mock import MagicMock

import pytest

from src.core.repositories.users import UsersRepository
from src.core.services.users import UsersService


@pytest.fixture
def users_service(users_repository: MagicMock) -> UsersService:
    """
    This fixture returns a UsersService with a repository double.
    """
    return UsersService(cast(UsersRepository, users_repository))
