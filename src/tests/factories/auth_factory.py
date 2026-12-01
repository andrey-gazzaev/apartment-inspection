"""
This module contains the auth schema factory.
"""

from datetime import UTC, datetime, timedelta

from src.core.schemas.auth import AuthSchema


def create_auth_schema(
    jti: int = 1,
    user_id: int = 1,
    token_hash: str = "active-refresh-token",
) -> AuthSchema:
    """
    This function creates an active auth schema.
    """
    expires_at = datetime.now(UTC).replace(tzinfo=None) + timedelta(hours=1)
    return AuthSchema(
        jti=jti,
        user_id=user_id,
        token_hash=token_hash,
        expires_at=expires_at,
    )
