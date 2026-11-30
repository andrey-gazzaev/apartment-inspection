"""
This module contains the Token class.
"""


class Token:
    """
    Token model.
    """

    access_token: str
    """
    The access token.
    """

    refresh_token: str
    """
    The refresh token.
    """

    def __init__(self, access_token: str, refresh_token: str):
        self.access_token = access_token
        self.refresh_token = refresh_token
