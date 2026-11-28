"""
This module contains the User class.
"""

from src.core.models.user_draft import UserDraft


class User(UserDraft):
    """
    User model.
    """

    user_id: int
    """
    The id of the user.
    """

    def __init__(self, user_id: int, first_name: str, last_name: str, email: str):
        self.user_id = user_id
        super().__init__(first_name, last_name, email)
