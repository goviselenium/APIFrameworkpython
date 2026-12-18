"""Order payload factory (Faker-backed)."""
from __future__ import annotations

from faker import Faker

from src.schemas.order_schema import OrderCreate, OrderItem

fake = Faker()


class OrderFactory:
    @staticmethod
    def item(**overrides: object) -> OrderItem:
        item = OrderItem(
            sku=f"SKU-{fake.bothify(text='??-####')}",
            quantity=fake.random_int(min=1, max=5),
            unit_price=round(fake.pyfloat(min_value=1, max_value=200, right_digits=2), 2),
        )
        return item.model_copy(update=overrides)  # type: ignore[arg-type,return-value]

    @staticmethod
    def create_payload(user_id: int, **overrides: object) -> OrderCreate:
        payload = OrderCreate(
            user_id=user_id,
            items=[OrderFactory.item(), OrderFactory.item()],
            currency="USD",
        )
        return payload.model_copy(update=overrides)  # type: ignore[arg-type,return-value]
