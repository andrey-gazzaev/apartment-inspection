"""Integration tests for the users HTTP API."""

from typing import NamedTuple, cast

from fastapi.testclient import TestClient
from httpx import Response

FIRST_NAME = "Ada"
LAST_NAME = "Lovelace"
EMAIL = "ada@example.com"
SECOND_FIRST_NAME = "Grace"
SECOND_LAST_NAME = "Hopper"
SECOND_EMAIL = "grace@example.com"
REPLACED_FIRST_NAME = "Augusta"
REPLACED_LAST_NAME = "King"
REPLACED_EMAIL = "augusta@example.com"
FREE_EMAIL = "ada.free@example.com"
PASSWORD = "secret"
REGISTER_PATH = "/api/v1/register"
PROFILE_PATH = "/api/v1/profile"
USERS_PATH = "/api/v1/users"
DUPLICATE_EMAIL_MESSAGE = "User with this email already exists"
USER_NOT_FOUND_MESSAGE = "User not found"


class Account(NamedTuple):
    """An account opened through registration."""

    access_token: str
    user_id: int
    first_name: str
    last_name: str
    email: str


def _register_payload(
    *,
    first_name: str = FIRST_NAME,
    last_name: str = LAST_NAME,
    email: str = EMAIL,
) -> dict[str, str]:
    """Public registration body."""
    return {
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "password": PASSWORD,
    }


def _register(
    client: TestClient,
    *,
    first_name: str = FIRST_NAME,
    last_name: str = LAST_NAME,
    email: str = EMAIL,
) -> Response:
    """Register an account through the public API."""
    return cast(
        Response,
        client.post(
            REGISTER_PATH,
            json=_register_payload(
                first_name=first_name,
                last_name=last_name,
                email=email,
            ),
        ),
    )


def _access_token(response: Response) -> str:
    """Read the access token from a successful auth response."""
    body = response.json()
    token = body["token"]
    assert isinstance(token, str)
    assert token
    return token


def _refresh_token(response: Response) -> str:
    """Read the refresh cookie from an auth response."""
    cookie = response.headers["set-cookie"].split(";", maxsplit=1)[0]
    name, value = cookie.split("=", maxsplit=1)
    assert name == "refresh_token"
    assert value
    return value


def _authorization(access_token: str) -> dict[str, str]:
    """Bearer header for an access token."""
    return {"Authorization": f"Bearer {access_token}"}


def _user_path(user_id: int) -> str:
    """Path of one account."""
    return f"{USERS_PATH}/{user_id}"


def _profile(
    *,
    user_id: int,
    first_name: str,
    last_name: str,
    email: str,
) -> dict[str, object]:
    """Public account profile."""
    return {
        "user_id": user_id,
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
    }


def _account_profile(account: Account) -> dict[str, object]:
    """Public profile of an opened account."""
    return _profile(
        user_id=account.user_id,
        first_name=account.first_name,
        last_name=account.last_name,
        email=account.email,
    )


def _account_body(
    *,
    first_name: str,
    last_name: str,
    email: str,
) -> dict[str, str]:
    """Full account body accepted by create and replace."""
    return {
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
    }


def _open_account(
    client: TestClient,
    *,
    first_name: str = FIRST_NAME,
    last_name: str = LAST_NAME,
    email: str = EMAIL,
) -> Account:
    """Register an account and read its public profile."""
    registered = _register(
        client,
        first_name=first_name,
        last_name=last_name,
        email=email,
    )
    assert registered.status_code == 200
    access_token = _access_token(registered)
    response = client.get(PROFILE_PATH, headers=_authorization(access_token))
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"user_id", "first_name", "last_name", "email"}
    user_id = body["user_id"]
    assert isinstance(user_id, int)
    assert body["first_name"] == first_name
    assert body["last_name"] == last_name
    assert body["email"] == email
    return Account(
        access_token=access_token,
        user_id=user_id,
        first_name=first_name,
        last_name=last_name,
        email=email,
    )


def _registered_refresh_token(client: TestClient) -> str:
    """Refresh token from a completed registration."""
    registered = _register(client)
    assert registered.status_code == 200
    return _refresh_token(registered)


def _assert_directory(body: object, profiles: list[dict[str, object]]) -> None:
    """The directory contains exactly these public profiles."""
    assert isinstance(body, dict)
    assert set(body) == {"users"}
    users = body["users"]
    assert isinstance(users, list)
    assert len(users) == len(profiles)
    actual: dict[str, object] = {}
    for user in users:
        assert isinstance(user, dict)
        email = user["email"]
        assert isinstance(email, str)
        actual[email] = user
    expected = {str(profile["email"]): profile for profile in profiles}
    assert actual == expected


def test_get_users_returns_every_registered_account(client: TestClient) -> None:
    """The directory lists every registered account."""
    # Arrange
    first = _open_account(client)
    second = _open_account(
        client,
        first_name=SECOND_FIRST_NAME,
        last_name=SECOND_LAST_NAME,
        email=SECOND_EMAIL,
    )

    # Act
    response = client.get(USERS_PATH, headers=_authorization(first.access_token))

    # Assert
    assert response.status_code == 200
    _assert_directory(
        response.json(),
        [_account_profile(first), _account_profile(second)],
    )


def test_get_users_returns_empty_list_when_no_accounts(client: TestClient) -> None:
    """Removing the only account leaves an empty directory."""
    # Arrange
    account = _open_account(client)
    deleted = client.delete(
        _user_path(account.user_id),
        headers=_authorization(account.access_token),
    )
    assert deleted.status_code == 204

    # Act
    response = client.get(USERS_PATH, headers=_authorization(account.access_token))

    # Assert
    assert response.status_code == 200
    assert response.json() == {"users": []}


def test_get_user_returns_existing_account(client: TestClient) -> None:
    """One account can read another account's public profile."""
    # Arrange
    first = _open_account(client)
    second = _open_account(
        client,
        first_name=SECOND_FIRST_NAME,
        last_name=SECOND_LAST_NAME,
        email=SECOND_EMAIL,
    )

    # Act
    response = client.get(
        _user_path(second.user_id),
        headers=_authorization(first.access_token),
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == _account_profile(second)


def test_get_user_rejects_unknown_id(client: TestClient) -> None:
    """An id that belongs to no account is rejected."""
    # Arrange
    account = _open_account(client)
    unknown_id = account.user_id + 1

    # Act
    response = client.get(
        _user_path(unknown_id),
        headers=_authorization(account.access_token),
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {"message": USER_NOT_FOUND_MESSAGE}


def test_create_user_returns_created_account(client: TestClient) -> None:
    """Creating an account returns it and makes that profile readable."""
    # Arrange
    caller = _open_account(client)
    payload = _account_body(
        first_name=SECOND_FIRST_NAME,
        last_name=SECOND_LAST_NAME,
        email=SECOND_EMAIL,
    )

    # Act
    response = client.post(
        USERS_PATH,
        headers=_authorization(caller.access_token),
        json=payload,
    )

    # Assert
    assert response.status_code == 201
    body = response.json()
    assert isinstance(body, dict)
    created_id = body["user_id"]
    assert isinstance(created_id, int)
    assert created_id != caller.user_id
    created = _profile(
        user_id=created_id,
        first_name=SECOND_FIRST_NAME,
        last_name=SECOND_LAST_NAME,
        email=SECOND_EMAIL,
    )
    assert body == created
    fetched = client.get(
        _user_path(created_id),
        headers=_authorization(caller.access_token),
    )
    assert fetched.status_code == 200
    assert fetched.json() == created
    listed = client.get(USERS_PATH, headers=_authorization(caller.access_token))
    assert listed.status_code == 200
    _assert_directory(listed.json(), [_account_profile(caller), created])


def test_create_user_rejects_duplicate_email(client: TestClient) -> None:
    """Creating an account with a registered email is rejected."""
    # Arrange
    account = _open_account(client)
    payload = _account_body(
        first_name=account.first_name,
        last_name=account.last_name,
        email=account.email,
    )

    # Act
    response = client.post(
        USERS_PATH,
        headers=_authorization(account.access_token),
        json=payload,
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {"message": DUPLICATE_EMAIL_MESSAGE}


def test_update_user_replaces_account(client: TestClient) -> None:
    """Replacing an account returns the submitted profile."""
    # Arrange
    account = _open_account(client)
    payload = _account_body(
        first_name=REPLACED_FIRST_NAME,
        last_name=REPLACED_LAST_NAME,
        email=REPLACED_EMAIL,
    )
    replaced = _profile(
        user_id=account.user_id,
        first_name=REPLACED_FIRST_NAME,
        last_name=REPLACED_LAST_NAME,
        email=REPLACED_EMAIL,
    )

    # Act
    response = client.put(
        _user_path(account.user_id),
        headers=_authorization(account.access_token),
        json=payload,
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == replaced
    fetched = client.get(
        _user_path(account.user_id),
        headers=_authorization(account.access_token),
    )
    assert fetched.status_code == 200
    assert fetched.json() == replaced


def test_update_user_keeps_the_same_email(client: TestClient) -> None:
    """Replacing the name keeps the account's current email."""
    # Arrange
    account = _open_account(client)
    payload = _account_body(
        first_name=REPLACED_FIRST_NAME,
        last_name=REPLACED_LAST_NAME,
        email=account.email,
    )
    replaced = _profile(
        user_id=account.user_id,
        first_name=REPLACED_FIRST_NAME,
        last_name=REPLACED_LAST_NAME,
        email=account.email,
    )

    # Act
    response = client.put(
        _user_path(account.user_id),
        headers=_authorization(account.access_token),
        json=payload,
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == replaced
    fetched = client.get(
        _user_path(account.user_id),
        headers=_authorization(account.access_token),
    )
    assert fetched.status_code == 200
    assert fetched.json() == replaced


def test_update_user_rejects_another_accounts_email(client: TestClient) -> None:
    """Replacing an account with another account's email is rejected."""
    # Arrange
    first = _open_account(client)
    second = _open_account(
        client,
        first_name=SECOND_FIRST_NAME,
        last_name=SECOND_LAST_NAME,
        email=SECOND_EMAIL,
    )
    payload = _account_body(
        first_name=REPLACED_FIRST_NAME,
        last_name=REPLACED_LAST_NAME,
        email=second.email,
    )

    # Act
    response = client.put(
        _user_path(first.user_id),
        headers=_authorization(first.access_token),
        json=payload,
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {"message": DUPLICATE_EMAIL_MESSAGE}
    fetched = client.get(
        _user_path(first.user_id),
        headers=_authorization(first.access_token),
    )
    assert fetched.status_code == 200
    assert fetched.json() == _account_profile(first)


def test_patch_user_changes_only_submitted_fields(client: TestClient) -> None:
    """A partial change returns the full profile and keeps the other fields."""
    # Arrange
    account = _open_account(client)
    payload = {"first_name": REPLACED_FIRST_NAME}
    patched = _profile(
        user_id=account.user_id,
        first_name=REPLACED_FIRST_NAME,
        last_name=account.last_name,
        email=account.email,
    )

    # Act
    response = client.patch(
        _user_path(account.user_id),
        headers=_authorization(account.access_token),
        json=payload,
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == patched
    fetched = client.get(
        _user_path(account.user_id),
        headers=_authorization(account.access_token),
    )
    assert fetched.status_code == 200
    assert fetched.json() == patched


def test_patch_user_replaces_email_when_it_is_free(client: TestClient) -> None:
    """A free email replaces only the email and returns the full profile."""
    # Arrange
    first = _open_account(client)
    _open_account(
        client,
        first_name=SECOND_FIRST_NAME,
        last_name=SECOND_LAST_NAME,
        email=SECOND_EMAIL,
    )
    payload = {"email": FREE_EMAIL}
    patched = _profile(
        user_id=first.user_id,
        first_name=first.first_name,
        last_name=first.last_name,
        email=FREE_EMAIL,
    )

    # Act
    response = client.patch(
        _user_path(first.user_id),
        headers=_authorization(first.access_token),
        json=payload,
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == patched
    fetched = client.get(
        _user_path(first.user_id),
        headers=_authorization(first.access_token),
    )
    assert fetched.status_code == 200
    assert fetched.json() == patched


def test_patch_user_rejects_unknown_id(client: TestClient) -> None:
    """Patching an id that belongs to no account is rejected."""
    # Arrange
    account = _open_account(client)
    unknown_id = account.user_id + 1
    payload = {"first_name": REPLACED_FIRST_NAME}

    # Act
    response = client.patch(
        _user_path(unknown_id),
        headers=_authorization(account.access_token),
        json=payload,
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {"message": USER_NOT_FOUND_MESSAGE}


def test_patch_user_rejects_another_accounts_email(client: TestClient) -> None:
    """Patching an account onto another account's email is rejected."""
    # Arrange
    first = _open_account(client)
    second = _open_account(
        client,
        first_name=SECOND_FIRST_NAME,
        last_name=SECOND_LAST_NAME,
        email=SECOND_EMAIL,
    )
    payload = {"email": second.email}

    # Act
    response = client.patch(
        _user_path(first.user_id),
        headers=_authorization(first.access_token),
        json=payload,
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {"message": DUPLICATE_EMAIL_MESSAGE}
    fetched = client.get(
        _user_path(first.user_id),
        headers=_authorization(first.access_token),
    )
    assert fetched.status_code == 200
    assert fetched.json() == _account_profile(first)


def test_delete_user_removes_account(client: TestClient) -> None:
    """Deleting an account removes it from the directory."""
    # Arrange
    first = _open_account(client)
    second = _open_account(
        client,
        first_name=SECOND_FIRST_NAME,
        last_name=SECOND_LAST_NAME,
        email=SECOND_EMAIL,
    )

    # Act
    response = client.delete(
        _user_path(second.user_id),
        headers=_authorization(first.access_token),
    )

    # Assert
    assert response.status_code == 204
    assert response.json() == {"message": "User deleted successfully"}
    missing = client.get(
        _user_path(second.user_id),
        headers=_authorization(first.access_token),
    )
    assert missing.status_code == 400
    assert missing.json() == {"message": USER_NOT_FOUND_MESSAGE}
    listed = client.get(USERS_PATH, headers=_authorization(first.access_token))
    assert listed.status_code == 200
    _assert_directory(listed.json(), [_account_profile(first)])


def test_get_users_rejects_missing_credentials(client: TestClient) -> None:
    """A directory request without a bearer token is rejected."""
    # Arrange
    headers: dict[str, str] = {}

    # Act
    response = client.get(USERS_PATH, headers=headers)

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


def test_get_users_rejects_invalid_token(client: TestClient) -> None:
    """A directory request with a malformed bearer token is rejected."""
    # Arrange
    headers = _authorization("not-a-token")

    # Act
    response = client.get(USERS_PATH, headers=headers)

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid token"}


def test_get_users_rejects_refresh_token(client: TestClient) -> None:
    """A refresh token cannot be used to read the directory."""
    # Arrange
    refresh_token = _registered_refresh_token(client)

    # Act
    response = client.get(USERS_PATH, headers=_authorization(refresh_token))

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid token"}


def test_get_user_rejects_missing_credentials(client: TestClient) -> None:
    """An account request without a bearer token is rejected."""
    # Arrange
    headers: dict[str, str] = {}
    path = _user_path(1)

    # Act
    response = client.get(path, headers=headers)

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


def test_get_user_rejects_invalid_token(client: TestClient) -> None:
    """An account request with a malformed bearer token is rejected."""
    # Arrange
    headers = _authorization("not-a-token")
    path = _user_path(1)

    # Act
    response = client.get(path, headers=headers)

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid token"}


def test_get_user_rejects_refresh_token(client: TestClient) -> None:
    """A refresh token cannot be used to read an account."""
    # Arrange
    refresh_token = _registered_refresh_token(client)
    path = _user_path(1)

    # Act
    response = client.get(path, headers=_authorization(refresh_token))

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid token"}


def test_create_user_rejects_missing_credentials(client: TestClient) -> None:
    """Creating an account without a bearer token is rejected."""
    # Arrange
    headers: dict[str, str] = {}
    payload = _account_body(
        first_name=FIRST_NAME,
        last_name=LAST_NAME,
        email=EMAIL,
    )

    # Act
    response = client.post(USERS_PATH, headers=headers, json=payload)

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


def test_create_user_rejects_invalid_token(client: TestClient) -> None:
    """Creating an account with a malformed bearer token is rejected."""
    # Arrange
    headers = _authorization("not-a-token")
    payload = _account_body(
        first_name=FIRST_NAME,
        last_name=LAST_NAME,
        email=EMAIL,
    )

    # Act
    response = client.post(USERS_PATH, headers=headers, json=payload)

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid token"}


def test_create_user_rejects_refresh_token(client: TestClient) -> None:
    """A refresh token cannot be used to create an account."""
    # Arrange
    refresh_token = _registered_refresh_token(client)
    payload = _account_body(
        first_name=SECOND_FIRST_NAME,
        last_name=SECOND_LAST_NAME,
        email=SECOND_EMAIL,
    )

    # Act
    response = client.post(
        USERS_PATH,
        headers=_authorization(refresh_token),
        json=payload,
    )

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid token"}


def test_update_user_rejects_missing_credentials(client: TestClient) -> None:
    """Replacing an account without a bearer token is rejected."""
    # Arrange
    headers: dict[str, str] = {}
    path = _user_path(1)
    payload = _account_body(
        first_name=FIRST_NAME,
        last_name=LAST_NAME,
        email=EMAIL,
    )

    # Act
    response = client.put(path, headers=headers, json=payload)

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


def test_update_user_rejects_invalid_token(client: TestClient) -> None:
    """Replacing an account with a malformed bearer token is rejected."""
    # Arrange
    headers = _authorization("not-a-token")
    path = _user_path(1)
    payload = _account_body(
        first_name=FIRST_NAME,
        last_name=LAST_NAME,
        email=EMAIL,
    )

    # Act
    response = client.put(path, headers=headers, json=payload)

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid token"}


def test_update_user_rejects_refresh_token(client: TestClient) -> None:
    """A refresh token cannot be used to replace an account."""
    # Arrange
    refresh_token = _registered_refresh_token(client)
    path = _user_path(1)
    payload = _account_body(
        first_name=REPLACED_FIRST_NAME,
        last_name=REPLACED_LAST_NAME,
        email=REPLACED_EMAIL,
    )

    # Act
    response = client.put(path, headers=_authorization(refresh_token), json=payload)

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid token"}


def test_delete_user_rejects_missing_credentials(client: TestClient) -> None:
    """Deleting an account without a bearer token is rejected."""
    # Arrange
    headers: dict[str, str] = {}
    path = _user_path(1)

    # Act
    response = client.delete(path, headers=headers)

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


def test_delete_user_rejects_invalid_token(client: TestClient) -> None:
    """Deleting an account with a malformed bearer token is rejected."""
    # Arrange
    headers = _authorization("not-a-token")
    path = _user_path(1)

    # Act
    response = client.delete(path, headers=headers)

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid token"}


def test_delete_user_rejects_refresh_token(client: TestClient) -> None:
    """A refresh token cannot be used to delete an account."""
    # Arrange
    refresh_token = _registered_refresh_token(client)
    path = _user_path(1)

    # Act
    response = client.delete(path, headers=_authorization(refresh_token))

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid token"}


def test_patch_user_rejects_missing_credentials(client: TestClient) -> None:
    """Patching an account without a bearer token is rejected."""
    # Arrange
    headers: dict[str, str] = {}
    path = _user_path(1)
    payload = {"first_name": FIRST_NAME}

    # Act
    response = client.patch(path, headers=headers, json=payload)

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


def test_patch_user_rejects_invalid_token(client: TestClient) -> None:
    """Patching an account with a malformed bearer token is rejected."""
    # Arrange
    headers = _authorization("not-a-token")
    path = _user_path(1)
    payload = {"first_name": FIRST_NAME}

    # Act
    response = client.patch(path, headers=headers, json=payload)

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid token"}


def test_patch_user_rejects_refresh_token(client: TestClient) -> None:
    """A refresh token cannot be used to patch an account."""
    # Arrange
    refresh_token = _registered_refresh_token(client)
    path = _user_path(1)
    payload = {"first_name": REPLACED_FIRST_NAME}

    # Act
    response = client.patch(path, headers=_authorization(refresh_token), json=payload)

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid token"}
