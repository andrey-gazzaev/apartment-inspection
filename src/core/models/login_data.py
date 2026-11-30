"""
This module contains the LoginData class.
"""


class LoginData:
    """
    Login data model.
    """

    email: str
    """
    The email of the user.
    """

    password: str
    """
    The password of the user.
    """

    def __init__(self, email: str, password: str):
        self.email = email
        self.password = password
