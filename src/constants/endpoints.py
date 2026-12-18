"""Project-wide endpoint constants. No string literals in clients or tests."""
from __future__ import annotations


class Endpoints:
    """REST endpoint templates for the services under test."""

    # Auth service
    OAUTH_TOKEN = "/oauth/token"

    # Users service
    USERS = "/api/v1/users"
    USER = "/api/v1/users/{user_id}"

    # Orders service
    ORDERS = "/api/v1/orders"
    ORDER = "/api/v1/orders/{order_id}"
    ORDER_PAY = "/api/v1/orders/{order_id}/pay"
