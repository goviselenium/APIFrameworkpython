"""Reusable pytest fixtures: request context, token, service clients, cleanup.

Scope rules (pytest-xdist safe: each worker gets its own instances):
- `api_request_context`  -> session (per worker): one Playwright context
- `auth_headers`         -> session (per worker): one token fetch per worker
- `users_client`/`orders_client` -> function: per-test client with bearer header
- `cleanup_users`        -> function: registers created user ids, deletes in teardown
"""
from __future__ import annotations

from collections.abc import Callable, Generator
from typing import Any

import pytest
from playwright.sync_api import sync_playwright

from config.settings import Settings, get_settings
from src.clients.auth_client import AuthClient
from src.clients.orders_client import OrdersClient
from src.clients.users_client import UsersClient


@pytest.fixture(scope="session")
def settings() -> Settings:
    """Validated configuration; fails fast on missing/invalid values."""
    return get_settings()


@pytest.fixture(scope="session")
def api_request_context(settings: Settings) -> Generator[Any, None, None]:
    """Playwright APIRequestContext with base URL and default timeout pre-set."""
    with sync_playwright() as playwright:  # type: Playwright
        context = playwright.request.new_context(
            base_url=settings.base_url,
            extra_http_headers={"Accept": "application/json"},
            timeout=settings.request_timeout_ms,
        )
        yield context
        context.dispose()


@pytest.fixture(scope="session")
def auth_headers(settings: Settings, api_request_context: Any) -> dict[str, str]:
    """Session-scoped (per xdist worker) cached bearer token.

    Fails fast on real environments without credentials; returns a placeholder
    header when targeting localhost so offline mock runs stay executable.
    """
    if not (settings.oauth_client_id and settings.oauth_client_secret) and not (
        settings.test_username and settings.test_password
    ):
        if "127.0.0.1" not in settings.base_url and "localhost" not in settings.base_url:
            pytest.fail(
                "Auth credentials missing: set OAUTH_CLIENT_ID/OAUTH_CLIENT_SECRET "
                "or TEST_USERNAME/TEST_PASSWORD in the active .env file"
            )
        return {"Authorization": "Bearer offline-unauthenticated"}
    auth_client = AuthClient(api_request_context, settings)
    token = (
        auth_client.fetch_password_token()
        if settings.test_username and settings.test_password
        else auth_client.fetch_client_credentials_token()
    )
    if token.is_expired:  # defensive: refetch instead of caching a dying token
        token = auth_client.fetch_client_credentials_token()
    return token.authorization_header()


@pytest.fixture()
def users_client(
    settings: Settings, api_request_context: Any, auth_headers: dict[str, str]
) -> UsersClient:
    return UsersClient(api_request_context, settings).set_token(auth_headers)


@pytest.fixture()
def orders_client(
    settings: Settings, api_request_context: Any, auth_headers: dict[str, str]
) -> OrdersClient:
    return OrdersClient(api_request_context, settings).set_token(auth_headers)


@pytest.fixture()
def cleanup_users(users_client: UsersClient) -> Generator[Callable[..., str], None, None]:
    """Register created user ids and delete them all at teardown."""
    created: list[str | int] = []

    def register(response: Any) -> str:
        user_id = str(response.json()["id"])
        created.append(user_id)
        return user_id

    yield register
    for user_id in created:
        try:
            users_client.delete_user(user_id)
        except Exception:  # noqa: BLE001 - teardown must never mask the test result
            users_client.log.warning("Cleanup failed for user %s", user_id)


@pytest.fixture()
def mock_api(api_request_context: Any, settings: Settings):
    """Start the in-process mock API and yield a client factory bound to it.

    Usage:
        users = mock_api(UsersClient)          # mocked users client
        orders = mock_api(OrdersClient)        # mocked orders client
        server = mock_api.server               # inspect server state
    The shared session settings object is never mutated, so this is xdist-safe.
    """
    from src.clients.base_client import BaseApiClient
    from src.utils.mock_server import MockAPIServer

    with MockAPIServer() as server:

        def factory(client_cls: type[BaseApiClient]) -> BaseApiClient:
            return client_cls(api_request_context, settings, base_url_override=server.base_url)

        factory.server = server  # type: ignore[attr-defined]
        yield factory


@pytest.fixture()
def unauthenticated_users_client(
    settings: Settings, api_request_context: Any
) -> UsersClient:
    """Client without bearer header, for auth-negative tests."""
    return UsersClient(api_request_context, settings)


__all__ = [
    "settings",
    "api_request_context",
    "auth_headers",
    "users_client",
    "orders_client",
    "cleanup_users",
    "mock_api",
    "unauthenticated_users_client",
]
