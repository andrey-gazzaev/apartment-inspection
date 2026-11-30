"""
This module contains the AppError class.
"""

from enum import Enum

AppErrorEnumType = Enum(
    "AppErrorEnumType",
    ["not_found", "bad_request", "conflict", "unauthorized", "database"],
)


class AppError(Exception):
    """
    This class is used to represent an application error.
    """

    def __init__(self, message: str, error_type: AppErrorEnumType):
        self.message = message
        self.error_type = error_type
        super().__init__(self.message)
