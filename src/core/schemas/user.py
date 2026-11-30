"""
This module contains the UserSchema class.
"""

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.db import Base


class UserSchema(Base):
    """
    User schema.
    """

    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    first_name: Mapped[str] = mapped_column(String, index=True, nullable=False)

    last_name: Mapped[str] = mapped_column(String, index=True, nullable=True)

    email: Mapped[str] = mapped_column(String, index=True, nullable=False, unique=True)

    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
