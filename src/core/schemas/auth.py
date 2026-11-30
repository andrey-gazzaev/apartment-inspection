"""
This module contains the AuthSchema class.
"""

from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.db import Base


class AuthSchema(Base):
    """
    Auth schema.
    """

    __tablename__ = "auth"

    jti: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.user_id"), index=True
    )

    token_hash: Mapped[str] = mapped_column(String, index=True, nullable=False)

    expires_at: Mapped[datetime] = mapped_column(DateTime, index=True, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        index=True,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )

    revoked_at: Mapped[datetime] = mapped_column(DateTime, index=True, nullable=True)
