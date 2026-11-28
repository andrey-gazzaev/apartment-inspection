"""
This module contains the UserDto class.
"""

from pydantic import BaseModel, Field


class UserDto(BaseModel):
    """
    User DTO.
    """

    user_id: int = Field(..., description="The id of the user")
    """
    The id of the user.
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
