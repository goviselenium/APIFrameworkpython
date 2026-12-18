"""Reusable Pydantic v2 response/request schemas with strict validation.

Rules: response schemas use `model_config = ConfigDict(extra="forbid")` so
unexpected API fields fail contract tests; request factories use the
`*Create`/`*Update` variants.
"""
from src.schemas.order_schema import Order, OrderCreate  # noqa: F401
from src.schemas.user_schema import User, UserCreate, UserUpdate  # noqa: F401
