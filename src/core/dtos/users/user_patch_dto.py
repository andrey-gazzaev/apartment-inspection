"""
This module contains the UserPatchDto class.
"""

from pydantic import BaseModel, Field


class UserPatchDto(BaseModel):
    """
    User patch DTO.
    """

    first_name: str | None = Field(default=None, description="The first name of the user")
    """
    The first name of the user.
    """

    last_name: str | None = Field(default=None, description="The last name of the user")
    """
    The last name of the user.
    """

    email: str | None = Field(default=None, description="The email of the user")
    """
    The email of the user.
    """
