"""
This module contains the UserPatch class.
"""


class UserPatch:
    """
    User patch model.
    """

    user_id: int
    """
    The id of the user.
    """

    first_name: str | None
    """
    The first name of the user.
    """

    last_name: str | None
    """
    The last name of the user.
    """

    email: str | None
    """
    The email of the user.
    """

    def __init__(
        self,
        user_id: int,
        first_name: str | None = None,
        last_name: str | None = None,
        email: str | None = None,
    ):
        self.user_id = user_id
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
