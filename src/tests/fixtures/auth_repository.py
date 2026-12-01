"""
This module contains the auth repository fixture.
"""

from typing import cast
from unittest.mock import MagicMock, create_autospec

import pytest

from src.core.repositories.auth import AuthRepository


@pytest.fixture
def auth_repository() -> MagicMock:
    """
    This fixture returns an auth repository double.
    """
    return cast(MagicMock, create_autospec(AuthRepository, instance=True))
