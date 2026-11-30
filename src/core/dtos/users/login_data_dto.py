"""
This module contains the LoginDataDto class.
"""
from pydantic import BaseModel, Field


class LoginDataDto(BaseModel):
    """
    Login data DTO.
    """

    email: str = Field(..., description="The email of the user")
    """
    The email of the user.
    """

    password: str = Field(..., description="The password of the user")
    """
    The password of the user.
    """
