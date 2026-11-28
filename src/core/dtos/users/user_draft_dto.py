"""
This module contains the UserDraftDto class.
"""

from pydantic import BaseModel, Field


class UserDraftDto(BaseModel):
    """
    User draft DTO.
    """

    first_name: str = Field(..., description="The first name of the user")
    """
    The first name of the user.
    """

    last_name: str = Field(..., description="The last name of the user")
    """
    The last name of the user.
    """

    email: str = Field(..., description="The email of the user")
    """
    The email of the user.
    """
