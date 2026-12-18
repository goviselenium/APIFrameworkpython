"""Component tests: full framework behaviour against the in-process mock API.

These run anywhere (CI, laptops) with zero external dependencies and verify
the framework itself: clients, retries, schema validation, factories, masking.
"""
from __future__ import annotations

import pytest

from src.clients.orders_client import OrdersClient
from src.clients.users_client import UsersClient
from src.factories.order_factory import OrderFactory
from src.factories.user_factory import UserFactory
from src.schemas.order_schema import Order
from src.schemas.user_schema import User
from src.utils.assertions import assert_content_type_json, assert_sla, assert_status
from src.utils.data_loader import load_dataset

pytestmark = pytest.mark.component


@pytest.fixture()
def mock_users(mock_api) -> UsersClient:
    return mock_api(UsersClient)


@pytest.fixture()
def mock_orders(mock_api) -> OrdersClient:
    return mock_api(OrdersClient)


def test_health_endpoint(mock_users: UsersClient):
    response = mock_users.get("/health")
    assert_status(response, 200)
    assert response.json()["status"] == "ok"


def test_create_and_get_user_roundtrip(mock_users: UsersClient):
    payload = UserFactory.create_payload()
    created = mock_users.create_user(payload)
    assert_status(created, 201)
    assert_content_type_json(created)
    user = User.model_validate(created.json())  # strict schema validation

    fetched = mock_users.get_user(user.id)
    assert_status(fetched, 200)
    assert User.model_validate(fetched.json()).email == payload.email


def test_update_and_delete_user(mock_users: UsersClient):
    user_id = str(mock_users.create_user(UserFactory.create_payload()).json()["id"])

    updated = mock_users.update_user(user_id, UserFactory.update_payload())
    assert_status(updated, 200)
    assert updated.json()["name"].startswith("updated-")

    deleted = mock_users.delete_user(user_id)
    assert_status(deleted, 204)
    assert_status(mock_users.get_user(user_id), 404)


def test_order_payment_flow(mock_users: UsersClient, mock_orders: OrdersClient):
    user_id = mock_users.create_user(UserFactory.create_payload()).json()["id"]
    order_response = mock_orders.create_order(OrderFactory.create_payload(user_id=user_id))
    assert_status(order_response, 201)
    order = Order.model_validate(order_response.json())
    assert order.status == "created"

    paid = mock_orders.pay_order(order.id)
    assert_status(paid, 200)
    assert Order.model_validate(paid.json()).status == "paid"


def test_response_meets_sla(mock_users: UsersClient, settings):
    assert_sla(mock_users.get("/health"), settings)


@pytest.mark.parametrize("row", load_dataset("users_test_data.json", key="users"))
def test_data_driven_user_creation(mock_users: UsersClient, row: dict):
    payload = UserFactory.create_payload(name=row["name"], email=row["email"], role=row["role"])
    response = mock_users.create_user(payload)
    assert_status(response, 201)
    assert response.json()["role"] == row["role"]


def test_factory_emails_are_unique(mock_users: UsersClient):
    emails = {UserFactory.create_payload().email for _ in range(50)}
    assert len(emails) == 50


def test_negative_invalid_payload():
    """The intentionally-invalid factory payload must fail strict validation."""
    from pydantic import ValidationError

    from src.schemas.user_schema import UserCreate

    with pytest.raises(ValidationError):
        UserCreate.model_validate(UserFactory.invalid_email_payload())
