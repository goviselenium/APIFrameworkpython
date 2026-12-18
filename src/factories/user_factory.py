"""User payload factory (Faker-backed)."""
from __future__ import annotations

import uuid

from faker import Faker

from src.schemas.user_schema import UserCreate, UserUpdate

fake = Faker()


class UserFactory:
    """Generates unique, schema-valid user payloads."""

    @staticmethod
    def create_payload(**overrides: object) -> UserCreate:
        payload = UserCreate(
            name=fake.name(),
            email=f"qa-{uuid.uuid4().hex[:10]}@example.com",
            role="customer",
        )
        return payload.model_copy(update=overrides)  # type: ignore[arg-type,return-value]

    @staticmethod
    def update_payload(**overrides: object) -> UserUpdate:
        payload = UserUpdate(
            name=f"updated-{fake.first_name()}",
            email=f"qa-updated-{uuid.uuid4().hex[:10]}@example.com",
        )
        return payload.model_copy(update=overrides)  # type: ignore[arg-type,return-value]

    @staticmethod
    def admin_payload() -> UserCreate:
        return UserFactory.create_payload(role="admin")

    @staticmethod
    def invalid_email_payload() -> dict:
        """Intentionally invalid payload for negative tests."""
        return {"name": fake.name(), "email": "not-an-email", "role": "customer"}
