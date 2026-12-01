"""
This module contains the users repository fixture.
"""

from typing import cast
from unittest.mock import MagicMock, create_autospec

import pytest

from src.core.repositories.users import UsersRepository


@pytest.fixture
def users_repository() -> MagicMock:
    """
    This fixture returns a users repository double.
    """
    return cast(MagicMock, create_autospec(UsersRepository, instance=True))
