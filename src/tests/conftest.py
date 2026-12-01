"""
This module contains the shared test fixtures.
"""

from src.tests.fixtures.auth_repository import auth_repository
from src.tests.fixtures.auth_service import auth_service
from src.tests.fixtures.password_hash import password_hash
from src.tests.fixtures.users_repository import users_repository

__all__ = [
    "auth_repository",
    "auth_service",
    "password_hash",
    "users_repository",
]
