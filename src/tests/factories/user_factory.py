"""
This module contains the user schema factory.
"""

from src.core.schemas.user import UserSchema


def create_user_schema(
    password_hash: str,
    user_id: int = 1,
    first_name: str = "Ada",
    last_name: str = "Lovelace",
    email: str = "ada@example.com",
) -> UserSchema:
    """
    This function creates a user schema.
    """
    return UserSchema(
        user_id=user_id,
        first_name=first_name,
        last_name=last_name,
        email=email,
        password_hash=password_hash,
    )
