"""
This module contains assertion helpers for AppError.
"""

from src.core.models.app_error import AppError, AppErrorEnumType


def assert_app_error(
    error: BaseException,
    message: str,
    error_type: AppErrorEnumType,
) -> None:
    """
    This function checks that an error matches the AppError contract.
    """
    assert isinstance(error, AppError)
    assert error.message == message
    assert error.error_type == error_type
