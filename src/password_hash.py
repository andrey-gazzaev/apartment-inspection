"""
This module contains the password hash.
"""

from pwdlib import PasswordHash


def get_password_hash() -> PasswordHash:
    """
    This function returns the password hash.
    """
    return PasswordHash.recommended()
