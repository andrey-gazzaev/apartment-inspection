"""
This module contains the RegisterData class.
"""


class RegisterData:
    """
    Register data model.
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

    password: str
    """
    The password of the user.
    """

    def __init__(self, first_name: str, last_name: str, email: str, password: str):
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.password = password
