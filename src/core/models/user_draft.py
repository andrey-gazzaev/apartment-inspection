"""
This module contains the UserDraft class.
"""


class UserDraft:
    """
    User draft model.
    """

    first_name: str
    """
    The first name of the user.
    """

    last_name: str
    """
    The last name of the user.
    """

    email: str
    """
    The email of the user.
    """

    def __init__(self, first_name: str, last_name: str, email: str):
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
