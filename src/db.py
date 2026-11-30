"""
This module contains the database configuration.
"""

import os
from collections.abc import Generator
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

engine = create_engine(os.environ["DATABASE_URL"])
SESSION_LOCAL = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    """
    Base class for all models.
    """


def get_db() -> Generator[Session]:
    """
    This function returns a database session.
    """
    db = SESSION_LOCAL()
    try:
        yield db
    finally:
        db.close()
