"""Smoke suite: critical-path checks that run on every commit against a real env."""
from __future__ import annotations

import pytest

from src.clients.users_client import UsersClient
from src.factories.user_factory import UserFactory
from src.schemas.user_schema import User
from src.utils.assertions import assert_status

pytestmark = [pytest.mark.smoke]


def test_health(users_client: UsersClient):
    response = users_client.get("/health")
    assert_status(response, 200)


def test_create_user_returns_valid_schema(users_client: UsersClient, cleanup_users):
    response = users_client.create_user(UserFactory.create_payload())
    assert_status(response, 201)
    cleanup_users(response)
    User.model_validate(response.json())
