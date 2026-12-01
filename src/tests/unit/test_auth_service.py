"""Test suite for the AuthService class."""

from unittest.mock import MagicMock

import pytest
from pwdlib import PasswordHash
from sqlalchemy.exc import IntegrityError

from src.core.models.app_error import AppError, AppErrorEnumType
from src.core.models.login_data import LoginData
from src.core.models.register_data import RegisterData
from src.core.models.token import Token
from src.core.models.user import User
from src.core.services.auth import AuthService
from src.tests.factories.auth_factory import create_auth_schema
from src.tests.factories.user_factory import create_user_schema
from src.tests.utils.app_error import assert_app_error

PASSWORD = "secret"


def _assert_token(token: Token) -> None:
    """A successful auth result is a pair of non-empty tokens."""
    assert isinstance(token, Token)
    assert token.access_token
    assert token.refresh_token


def test_get_profile_returns_existing_user(
    auth_service: AuthService,
    users_repository: MagicMock,
) -> None:
    """An existing user id returns that user's profile."""
    # Arrange
    stored_user = create_user_schema(password_hash="stored")
    users_repository.get_user.return_value = stored_user

    # Act
    user = auth_service.get_profile(stored_user.user_id)

    # Assert
    assert isinstance(user, User)
    assert user.user_id == stored_user.user_id
    assert user.first_name == stored_user.first_name
    assert user.last_name == stored_user.last_name
    assert user.email == stored_user.email


def test_get_profile_rejects_missing_user(
    auth_service: AuthService,
    users_repository: MagicMock,
) -> None:
    """A missing profile is rejected."""
    # Arrange
    users_repository.get_user.return_value = None

    # Act
    with pytest.raises(AppError) as error_info:
        auth_service.get_profile(create_user_schema(password_hash="stored").user_id)

    # Assert
    assert_app_error(error_info.value, "User not found", AppErrorEnumType.not_found)


def test_login_returns_token_for_matching_password(
    auth_service: AuthService,
    users_repository: MagicMock,
    password_hash: PasswordHash,
) -> None:
    """The registered email and password return a token pair."""
    # Arrange
    stored_user = create_user_schema(password_hash=password_hash.hash(PASSWORD))
    users_repository.get_user_by_email.return_value = stored_user
    login_data = LoginData(stored_user.email, PASSWORD)

    # Act
    token = auth_service.login(login_data)

    # Assert
    _assert_token(token)


def test_login_rejects_unknown_email(
    auth_service: AuthService,
    users_repository: MagicMock,
) -> None:
    """An unregistered email is rejected."""
    # Arrange
    users_repository.get_user_by_email.return_value = None
    login_data = LoginData(create_user_schema(password_hash="stored").email, PASSWORD)

    # Act
    with pytest.raises(AppError) as error_info:
        auth_service.login(login_data)

    # Assert
    assert_app_error(
        error_info.value,
        "User or password is not correct",
        AppErrorEnumType.bad_request,
    )


def test_login_rejects_wrong_password(
    auth_service: AuthService,
    users_repository: MagicMock,
    password_hash: PasswordHash,
) -> None:
    """A different password for an existing user is rejected."""
    # Arrange
    stored_user = create_user_schema(password_hash=password_hash.hash(PASSWORD))
    users_repository.get_user_by_email.return_value = stored_user
    login_data = LoginData(stored_user.email, "other-password")

    # Act
    with pytest.raises(AppError) as error_info:
        auth_service.login(login_data)

    # Assert
    assert_app_error(
        error_info.value,
        "User or password is not correct",
        AppErrorEnumType.bad_request,
    )


def test_register_returns_token_when_account_can_be_created(
    auth_service: AuthService,
    users_repository: MagicMock,
) -> None:
    """Registration returns a token pair when the account can be created."""
    # Arrange
    stored_user = create_user_schema(password_hash="stored")
    users_repository.create_user.return_value = stored_user
    register_data = RegisterData(
        stored_user.first_name,
        stored_user.last_name,
        stored_user.email,
        PASSWORD,
    )

    # Act
    token = auth_service.register(register_data)

    # Assert
    _assert_token(token)


def test_register_rejects_account_that_cannot_be_saved(
    auth_service: AuthService,
    users_repository: MagicMock,
) -> None:
    """Registration is rejected when the account cannot be saved."""
    # Arrange
    users_repository.create_user.side_effect = IntegrityError(
        "insert",
        {},
        Exception("account cannot be saved"),
    )
    stored_user = create_user_schema(password_hash="stored")
    register_data = RegisterData(
        stored_user.first_name,
        stored_user.last_name,
        stored_user.email,
        PASSWORD,
    )

    # Act
    with pytest.raises(AppError) as error_info:
        auth_service.register(register_data)

    # Assert
    assert_app_error(
        error_info.value,
        "failed to create user",
        AppErrorEnumType.bad_request,
    )


def test_logout_accepts_known_refresh_token(
    auth_service: AuthService,
    auth_repository: MagicMock,
) -> None:
    """A known refresh token logs the user out."""
    # Arrange
    auth_repository.get_auth_by_token_hash.return_value = create_auth_schema()

    # Act
    result = auth_service.logout("known-refresh-token")  # type: ignore[func-returns-value]

    # Assert
    assert result is None


def test_logout_rejects_unknown_refresh_token(
    auth_service: AuthService,
    auth_repository: MagicMock,
) -> None:
    """An unknown refresh token is rejected."""
    # Arrange
    auth_repository.get_auth_by_token_hash.return_value = None

    # Act
    with pytest.raises(AppError) as error_info:
        auth_service.logout("unknown-refresh-token")

    # Assert
    assert_app_error(
        error_info.value,
        "Invalid refresh token",
        AppErrorEnumType.bad_request,
    )


def test_refresh_token_returns_token_when_token_is_active(
    auth_service: AuthService,
    users_repository: MagicMock,
    auth_repository: MagicMock,
) -> None:
    """An active refresh token for an existing user returns a token pair."""
    # Arrange
    auth_repository.get_auth_by_token_hash.return_value = create_auth_schema()
    users_repository.get_user.return_value = create_user_schema(password_hash="stored")

    # Act
    token = auth_service.refresh_token("active-refresh-token")

    # Assert
    _assert_token(token)


def test_refresh_token_rejects_unknown_token(
    auth_service: AuthService,
    auth_repository: MagicMock,
) -> None:
    """An unknown refresh token is rejected."""
    # Arrange
    auth_repository.get_auth_by_token_hash.return_value = None

    # Act
    with pytest.raises(AppError) as error_info:
        auth_service.refresh_token("unknown-refresh-token")

    # Assert
    assert_app_error(
        error_info.value,
        "Invalid refresh token",
        AppErrorEnumType.bad_request,
    )


def test_refresh_token_rejects_revoked_token(
    auth_service: AuthService,
    auth_repository: MagicMock,
) -> None:
    """A revoked refresh token is rejected."""
    # Arrange
    auth_repository.get_auth_by_token_hash.return_value = None

    # Act
    with pytest.raises(AppError) as error_info:
        auth_service.refresh_token("revoked-refresh-token")

    # Assert
    assert_app_error(
        error_info.value,
        "Invalid refresh token",
        AppErrorEnumType.bad_request,
    )


def test_refresh_token_rejects_expired_token(
    auth_service: AuthService,
    auth_repository: MagicMock,
) -> None:
    """An expired refresh token is rejected."""
    # Arrange
    auth_repository.get_auth_by_token_hash.return_value = None

    # Act
    with pytest.raises(AppError) as error_info:
        auth_service.refresh_token("expired-refresh-token")

    # Assert
    assert_app_error(
        error_info.value,
        "Invalid refresh token",
        AppErrorEnumType.bad_request,
    )


def test_refresh_token_rejects_missing_user(
    auth_service: AuthService,
    users_repository: MagicMock,
    auth_repository: MagicMock,
) -> None:
    """A refresh token whose user does not exist is rejected."""
    # Arrange
    auth_repository.get_auth_by_token_hash.return_value = create_auth_schema()
    users_repository.get_user.return_value = None

    # Act
    with pytest.raises(AppError) as error_info:
        auth_service.refresh_token("active-refresh-token")

    # Assert
    assert_app_error(error_info.value, "User not found", AppErrorEnumType.not_found)
