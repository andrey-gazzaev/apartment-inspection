"""Test suite for the UsersService class."""

from unittest.mock import MagicMock

from src.core.models.user import User
from src.core.models.user_draft import UserDraft
from src.core.models.user_patch import UserPatch
from src.core.schemas.user import UserSchema
from src.core.services.users import UsersService
from src.tests.factories.user_factory import create_user_schema


def _assert_user(user: User, stored_user: UserSchema) -> None:
    """A user result exposes the stored public fields."""
    assert isinstance(user, User)
    assert user.user_id == stored_user.user_id
    assert user.first_name == stored_user.first_name
    assert user.last_name == stored_user.last_name
    assert user.email == stored_user.email


def test_get_all_users_returns_empty_list_when_no_users(
    users_service: UsersService,
    users_repository: MagicMock,
) -> None:
    """No stored users produce an empty list."""
    # Arrange
    users_repository.get_all_users.return_value = []

    # Act
    users = users_service.get_all_users()

    # Assert
    assert users == []


def test_get_all_users_returns_every_stored_user(
    users_service: UsersService,
    users_repository: MagicMock,
) -> None:
    """Every stored user is returned as a user, in the same order."""
    # Arrange
    stored_users = [
        create_user_schema(password_hash="stored"),
        create_user_schema(
            password_hash="stored",
            user_id=2,
            first_name="Grace",
            last_name="Hopper",
            email="grace@example.com",
        ),
    ]
    users_repository.get_all_users.return_value = stored_users

    # Act
    users = users_service.get_all_users()

    # Assert
    assert len(users) == len(stored_users)
    _assert_user(users[0], stored_users[0])
    _assert_user(users[1], stored_users[1])


def test_get_user_returns_existing_user(
    users_service: UsersService,
    users_repository: MagicMock,
) -> None:
    """An existing user id returns that user."""
    # Arrange
    stored_user = create_user_schema(password_hash="stored")
    users_repository.get_user.return_value = stored_user

    # Act
    user = users_service.get_user(stored_user.user_id)

    # Assert
    _assert_user(user, stored_user)


def test_create_user_returns_created_user(
    users_service: UsersService,
    users_repository: MagicMock,
) -> None:
    """A new account returns the created user."""
    # Arrange
    draft = UserDraft("Ada", "Lovelace", "ada@example.com")
    stored_user = create_user_schema(
        password_hash="stored",
        user_id=7,
        first_name=draft.first_name,
        last_name=draft.last_name,
        email=draft.email,
    )
    users_repository.create_user.return_value = stored_user

    # Act
    user = users_service.create_user(draft)

    # Assert
    assert isinstance(user, User)
    assert user.user_id == stored_user.user_id
    assert user.first_name == draft.first_name
    assert user.last_name == draft.last_name
    assert user.email == draft.email


def test_update_user_returns_updated_user(
    users_service: UsersService,
    users_repository: MagicMock,
) -> None:
    """An updated account returns the user with the submitted fields."""
    # Arrange
    submitted_user = User(1, "Grace", "Hopper", "grace@example.com")
    stored_user = create_user_schema(
        password_hash="stored",
        user_id=submitted_user.user_id,
        first_name=submitted_user.first_name,
        last_name=submitted_user.last_name,
        email=submitted_user.email,
    )
    users_repository.update_user.return_value = stored_user

    # Act
    user = users_service.update_user(submitted_user)

    # Assert
    assert isinstance(user, User)
    assert user.user_id == submitted_user.user_id
    assert user.first_name == submitted_user.first_name
    assert user.last_name == submitted_user.last_name
    assert user.email == submitted_user.email


def test_delete_user_completes_without_a_result(
    users_service: UsersService,
    users_repository: MagicMock,
) -> None:
    """Deleting a user finishes without a result."""
    # Arrange
    users_repository.delete_user.return_value = None
    user_id = create_user_schema(password_hash="stored").user_id

    # Act
    result = users_service.delete_user(user_id)  # type: ignore[func-returns-value]

    # Assert
    assert result is None


def test_patch_user_returns_patched_user(
    users_service: UsersService,
    users_repository: MagicMock,
) -> None:
    """A partial change returns the full stored user."""
    # Arrange
    stored_user = create_user_schema(
        password_hash="stored",
        first_name="Grace",
    )
    users_repository.patch_user.return_value = stored_user
    patch = UserPatch(stored_user.user_id, first_name=stored_user.first_name)

    # Act
    user = users_service.patch_user(patch)

    # Assert
    _assert_user(user, stored_user)
