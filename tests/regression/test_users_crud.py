"""Regression suite: full CRUD, isolation and data-driven coverage."""
from __future__ import annotations

import pytest

from src.clients.users_client import UsersClient
from src.factories.user_factory import UserFactory
from src.schemas.user_schema import User
from src.utils.assertions import assert_status
from src.utils.data_loader import load_dataset

pytestmark = [pytest.mark.regression]


def test_user_crud_lifecycle(users_client: UsersClient, cleanup_users):
    payload = UserFactory.create_payload()
    created = users_client.create_user(payload)
    assert_status(created, 201)
    user_id = cleanup_users(created)
    user = User.model_validate(created.json())
    assert user.email == payload.email

    updated = users_client.update_user(user_id, UserFactory.update_payload(name="Renamed User"))
    assert_status(updated, 200)
    assert updated.json()["name"] == "Renamed User"

    assert_status(users_client.delete_user(user_id), 204)
    assert_status(users_client.get_user(user_id), 404)


def test_get_missing_user_returns_404(users_client: UsersClient):
    assert_status(users_client.get_user(999_999_999), 404)


def test_created_users_are_isolated(users_client: UsersClient, cleanup_users):
    """Two users created in the same test must not collide (uniqueness check)."""
    first = users_client.create_user(UserFactory.create_payload())
    second = users_client.create_user(UserFactory.create_payload())
    assert_status(first, 201)
    assert_status(second, 201)
    cleanup_users(first)
    cleanup_users(second)
    assert first.json()["id"] != second.json()["id"]


@pytest.mark.parametrize("row", load_dataset("users_test_data.json", key="users"))
def test_create_users_from_dataset(users_client: UsersClient, cleanup_users, row: dict):
    response = users_client.create_user(
        UserFactory.create_payload(name=row["name"], email=row["email"], role=row["role"])
    )
    assert_status(response, 201)
    cleanup_users(response)
    assert response.json()["role"] == row["role"]


def test_duplicate_email_is_rejected(users_client: UsersClient, cleanup_users):
    payload = UserFactory.create_payload()
    first = users_client.create_user(payload)
    assert_status(first, 201)
    cleanup_users(first)

    duplicate = users_client.create_user(
        UserFactory.create_payload(email=payload.email)
    )
    assert duplicate.status in (409, 422), (
        f"Duplicate email should be rejected, got {duplicate.status}"
    )
