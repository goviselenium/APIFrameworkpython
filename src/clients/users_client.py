"""Users service object (Service Object Model)."""
from __future__ import annotations

from src.clients.base_client import ApiResponse, BaseApiClient
from src.constants.endpoints import Endpoints
from src.schemas.user_schema import UserCreate, UserUpdate


class UsersClient(BaseApiClient):
    def set_token(self, token_header: dict[str, str]) -> UsersClient:
        """Attach the bearer header obtained from the shared token fixture."""
        self.default_headers.update(token_header)
        return self

    def create_user(self, payload: UserCreate | dict) -> ApiResponse:
        body = payload.model_dump(exclude_none=True) if isinstance(payload, UserCreate) else payload
        return self.post(Endpoints.USERS, payload=body)

    def get_user(self, user_id: str | int) -> ApiResponse:
        return self.get(Endpoints.USER.format(user_id=user_id))

    def list_users(self) -> ApiResponse:
        return self.get(Endpoints.USERS)

    def update_user(self, user_id: str | int, payload: UserUpdate | dict) -> ApiResponse:
        body = payload.model_dump(exclude_none=True) if isinstance(payload, UserUpdate) else payload
        return self.put(Endpoints.USER.format(user_id=user_id), payload=body)

    def delete_user(self, user_id: str | int) -> ApiResponse:
        return self.delete(Endpoints.USER.format(user_id=user_id))
