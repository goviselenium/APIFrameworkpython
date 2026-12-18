"""Orders service object."""
from __future__ import annotations

from src.clients.base_client import ApiResponse, BaseApiClient
from src.constants.endpoints import Endpoints
from src.schemas.order_schema import OrderCreate


class OrdersClient(BaseApiClient):
    def set_token(self, token_header: dict[str, str]) -> OrdersClient:
        self.default_headers.update(token_header)
        return self

    def create_order(self, payload: OrderCreate | dict) -> ApiResponse:
        body = payload.model_dump(exclude_none=True) if isinstance(payload, OrderCreate) else payload
        return self.post(Endpoints.ORDERS, payload=body)

    def get_order(self, order_id: str | int) -> ApiResponse:
        return self.get(Endpoints.ORDER.format(order_id=order_id))

    def pay_order(self, order_id: str | int) -> ApiResponse:
        return self.post(Endpoints.ORDER_PAY.format(order_id=order_id), payload={})
