"""Order domain schemas (Pydantic v2)."""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class OrderItem(BaseModel):
    sku: str
    quantity: int = Field(..., gt=0)
    unit_price: float = Field(..., ge=0)


class OrderCreate(BaseModel):
    user_id: int
    items: list[OrderItem] = Field(..., min_length=1)
    currency: str = Field(default="USD", pattern="^[A-Z]{3}$")


class Order(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: int
    user_id: int
    items: list[OrderItem]
    currency: str = "USD"
    status: str
    created_at: str | None = None
