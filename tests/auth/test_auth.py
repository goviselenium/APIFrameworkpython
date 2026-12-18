"""Auth tests: token handling and unauthorized access behaviour."""
from __future__ import annotations

import pytest

from src.clients.users_client import UsersClient

pytestmark = [pytest.mark.auth]


def test_request_without_token_is_rejected(unauthenticated_users_client: UsersClient):
    """A real API must reject unauthenticated writes; the mock is permissive, so
    this test asserts the documented real-environment contract."""
    response = unauthenticated_users_client.create_user(
        {"name": "Anon", "email": "anon@example.com"}
    )
    if "127.0.0.1" in unauthenticated_users_client.base_url:
        pytest.skip("Mock server does not enforce auth")
    assert response.status in (401, 403), (
        f"Unauthenticated create should be rejected, got {response.status}"
    )


def test_token_header_format(auth_headers: dict):
    assert auth_headers.get("Authorization", "").startswith(("Bearer ", "bearer "))
