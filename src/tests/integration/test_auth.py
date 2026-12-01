"""Integration tests for the auth HTTP API."""

from typing import NamedTuple, cast

from fastapi.testclient import TestClient
from httpx import Response

FIRST_NAME = "Ada"
LAST_NAME = "Lovelace"
EMAIL = "ada@example.com"
PASSWORD = "secret"
REGISTER_PATH = "/api/v1/register"
LOGIN_PATH = "/api/v1/login"
LOGOUT_PATH = "/api/v1/logout"
REFRESH_PATH = "/api/v1/refresh-token"
PROFILE_PATH = "/api/v1/profile"


class AccountCredentials(NamedTuple):
    """Credentials returned by a completed registration or login."""

    access_token: str
    refresh_token: str


def _register_payload(email: str = EMAIL) -> dict[str, str]:
    """Public registration body."""
    return {
        "first_name": FIRST_NAME,
        "last_name": LAST_NAME,
        "email": email,
        "password": PASSWORD,
    }


def _register(client: TestClient, email: str = EMAIL) -> Response:
    """Register an account through the public API."""
    return cast(Response, client.post(REGISTER_PATH, json=_register_payload(email)))


def _login(
    client: TestClient,
    email: str = EMAIL,
    password: str = PASSWORD,
) -> Response:
    """Log in through the public API."""
    return cast(
        Response, client.post(LOGIN_PATH, json={"email": email, "password": password})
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


def _credentials(response: Response) -> AccountCredentials:
    """Read the credentials of a completed registration or login."""
    assert response.status_code == 200
    return AccountCredentials(_access_token(response), _refresh_token(response))


def _registered_account(client: TestClient, email: str = EMAIL) -> AccountCredentials:
    """An account created by the registration scenario."""
    return _credentials(_register(client, email))


def _signed_in_account(
    client: TestClient,
    email: str = EMAIL,
    password: str = PASSWORD,
) -> AccountCredentials:
    """A session opened by the login scenario."""
    return _credentials(_login(client, email, password))


def _authorization(access_token: str) -> dict[str, str]:
    """Bearer header for an access token."""
    return {"Authorization": f"Bearer {access_token}"}


def _set_refresh_cookie(client: TestClient, refresh_token: str) -> None:
    """Keep only this refresh cookie for the next request."""
    client.cookies.clear()
    client.cookies.set("refresh_token", refresh_token, path="/api/v1")


def _assert_profile(client: TestClient, access_token: str, email: str) -> None:
    """The access token opens the account's public profile."""
    response = client.get(PROFILE_PATH, headers=_authorization(access_token))
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"user_id", "first_name", "last_name", "email"}
    assert isinstance(body["user_id"], int)
    assert body["first_name"] == FIRST_NAME
    assert body["last_name"] == LAST_NAME
    assert body["email"] == email


def _assert_credentials(response: Response) -> AccountCredentials:
    """A successful auth response carries an access token and a refresh cookie."""
    set_cookie = response.headers["set-cookie"]
    assert "HttpOnly" in set_cookie
    assert "Path=/api/v1" in set_cookie
    return _credentials(response)


def test_register_returns_credentials_for_new_user(client: TestClient) -> None:
    """Registration returns credentials that open the new user's profile."""
    # Arrange
    payload = _register_payload()

    # Act
    response = client.post(REGISTER_PATH, json=payload)

    # Assert
    credentials = _assert_credentials(response)
    _assert_profile(client, credentials.access_token, EMAIL)


def test_register_rejects_duplicate_email(client: TestClient) -> None:
    """A second registration with the same email is rejected."""
    # Arrange
    _registered_account(client)

    # Act
    response = _register(client)

    # Assert
    assert response.status_code == 400
    assert response.json() == {"message": "User with this email already exists"}


def test_login_returns_credentials_for_registered_user(client: TestClient) -> None:
    """The registered email and password return credentials for that profile."""
    # Arrange
    registered = _registered_account(client)

    # Act
    response = _login(client)

    # Assert
    credentials = _assert_credentials(response)
    assert credentials.refresh_token != registered.refresh_token
    _assert_profile(client, credentials.access_token, EMAIL)


def test_login_rejects_unknown_email(client: TestClient) -> None:
    """An unregistered email is rejected."""
    # Arrange
    email = "unknown@example.com"

    # Act
    response = _login(client, email=email)

    # Assert
    assert response.status_code == 400
    assert response.json() == {"message": "User or password is not correct"}


def test_login_rejects_wrong_password(client: TestClient) -> None:
    """A different password for an existing user is rejected."""
    # Arrange
    _registered_account(client)

    # Act
    response = _login(client, password="other-password")

    # Assert
    assert response.status_code == 400
    assert response.json() == {"message": "User or password is not correct"}


def test_logout_revokes_refresh_token(client: TestClient) -> None:
    """Logout clears the refresh cookie and rejects that token afterwards."""
    # Arrange
    registered = _registered_account(client)

    # Act
    response = client.post(LOGOUT_PATH)

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": "Logged out successfully"}
    set_cookie = response.headers["set-cookie"]
    assert "Max-Age=0" in set_cookie
    assert "Path=/api/v1" in set_cookie

    _set_refresh_cookie(client, registered.refresh_token)
    reused = client.post(REFRESH_PATH)
    assert reused.status_code == 400
    assert reused.json() == {"message": "Invalid refresh token"}


def test_logout_rejects_missing_refresh_cookie(client: TestClient) -> None:
    """Logout without a refresh cookie is rejected."""
    # Arrange
    client.cookies.clear()

    # Act
    response = client.post(LOGOUT_PATH)

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Unauthorized"}


def test_logout_rejects_unknown_refresh_token(client: TestClient) -> None:
    """An unknown refresh token is rejected."""
    # Arrange
    _set_refresh_cookie(client, "unknown-token")

    # Act
    response = client.post(LOGOUT_PATH)

    # Assert
    assert response.status_code == 400
    assert response.json() == {"message": "Invalid refresh token"}


def test_refresh_token_rotates_credentials(client: TestClient) -> None:
    """An active refresh token is replaced and cannot be used again."""
    # Arrange
    registered = _registered_account(client)

    # Act
    response = client.post(REFRESH_PATH)

    # Assert
    credentials = _assert_credentials(response)
    assert credentials.refresh_token != registered.refresh_token
    _assert_profile(client, credentials.access_token, EMAIL)

    _set_refresh_cookie(client, registered.refresh_token)
    reused = client.post(REFRESH_PATH)
    assert reused.status_code == 400
    assert reused.json() == {"message": "Invalid refresh token"}


def test_refresh_token_rejects_missing_cookie(client: TestClient) -> None:
    """Refresh without a cookie is rejected."""
    # Arrange
    client.cookies.clear()

    # Act
    response = client.post(REFRESH_PATH)

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Unauthorized"}


def test_refresh_token_rejects_unknown_token(client: TestClient) -> None:
    """An unknown refresh token is rejected."""
    # Arrange
    _set_refresh_cookie(client, "unknown-token")

    # Act
    response = client.post(REFRESH_PATH)

    # Assert
    assert response.status_code == 400
    assert response.json() == {"message": "Invalid refresh token"}


def test_profile_rejects_missing_credentials(client: TestClient) -> None:
    """A profile request without a bearer token is rejected."""
    # Arrange
    headers: dict[str, str] = {}

    # Act
    response = client.get(PROFILE_PATH, headers=headers)

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


def test_profile_rejects_invalid_token(client: TestClient) -> None:
    """A profile request with a malformed bearer token is rejected."""
    # Arrange
    headers = _authorization("not-a-token")

    # Act
    response = client.get(PROFILE_PATH, headers=headers)

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid token"}


def test_profile_rejects_refresh_token(client: TestClient) -> None:
    """A refresh token cannot be used as an access token."""
    # Arrange
    registered = _registered_account(client)

    # Act
    response = client.get(
        PROFILE_PATH,
        headers=_authorization(registered.refresh_token),
    )

    # Assert
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid token"}


def test_logout_keeps_other_session_refresh_token(client: TestClient) -> None:
    """Logging out one session leaves the other session's refresh token usable."""
    # Arrange
    first = _registered_account(client)
    second = _signed_in_account(client)
    _set_refresh_cookie(client, first.refresh_token)

    # Act
    response = client.post(LOGOUT_PATH)

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": "Logged out successfully"}

    _set_refresh_cookie(client, second.refresh_token)
    refreshed = client.post(REFRESH_PATH)
    credentials = _assert_credentials(refreshed)
    _assert_profile(client, credentials.access_token, EMAIL)
