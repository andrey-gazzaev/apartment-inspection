"""
This module contains the password hash fixture.
"""

import pytest
from pwdlib import PasswordHash

from src.password_hash import get_password_hash


@pytest.fixture
def password_hash() -> PasswordHash:
    """
    This fixture returns the recommended password hash.
    """
    return get_password_hash()
