"""Faker-based payload factories.

Factories produce *schema-valid* payloads and guarantee uniqueness across
parallel workers (faker seeds are never fixed; combine with uuid suffixes for
fields with unique DB constraints).
"""
from src.factories.order_factory import OrderFactory  # noqa: F401
from src.factories.user_factory import UserFactory  # noqa: F401
