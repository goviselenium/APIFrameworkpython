"""Contract suite: strict schema validation of the users API surface."""
from __future__ import annotations

import pytest
from pydantic import ValidationError

from src.clients.users_client import UsersClient
from src.factories.user_factory import UserFactory
from src.schemas.user_schema import User
from src.utils.assertions import assert_content_type_json, assert_status

pytestmark = [pytest.mark.contract]


def test_user_response_contract(users_client: UsersClient, cleanup_users):
    response = users_client.create_user(UserFactory.create_payload())
    assert_status(response, 201)
    cleanup_users(response)
    assert_content_type_json(response)

    # extra="forbid": any unexpected field in the payload fails this test
    User.model_validate(response.json())


def test_user_list_contract(users_client: UsersClient, cleanup_users):
    cleanup_users(users_client.create_user(UserFactory.create_payload()))
    response = users_client.list_users()
    assert_status(response, 200)
    assert_content_type_json(response)
    assert isinstance(response.json(), list)
    for entry in response.json():
        User.model_validate(entry)


def test_contract_breaks_on_unknown_field(users_client: UsersClient, cleanup_users):
    """Guards the guard: extra fields really are rejected by the schema."""
    response = users_client.create_user(UserFactory.create_payload())
    assert_status(response, 201)
    cleanup_users(response)

    mutated = {**response.json(), "surprise_field": True}
    with pytest.raises(ValidationError):
        User.model_validate(mutated)
