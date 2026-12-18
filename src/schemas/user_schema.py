"""User domain schemas (Pydantic v2)."""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    """Payload for POST /users. Used by factories and data-driven tests."""

    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    role: str = Field(default="customer", pattern="^(customer|admin|support)$")


class UserUpdate(BaseModel):
    """Payload for PUT /users/{id}. All fields optional."""

    name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None
    role: str | None = Field(default=None, pattern="^(customer|admin|support)$")


class User(BaseModel):
    """Strict response schema for a user object. Unknown fields fail validation."""

    model_config = ConfigDict(extra="forbid")

    id: int
    name: str
    email: EmailStr
    role: str = "customer"
    created_at: str | None = None
    updated_at: str | None = None
