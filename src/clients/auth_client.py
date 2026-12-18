"""Auth service object: OAuth2 client-credentials and password token flows."""
from __future__ import annotations

import time
from dataclasses import dataclass

from src.clients.base_client import BaseApiClient
from src.constants.endpoints import Endpoints


@dataclass
class Token:
    access_token: str
    token_type: str = "Bearer"
    expires_at: float = 0.0

    @property
    def is_expired(self) -> bool:
        """True when fewer than 60s of validity remain."""
        return time.time() >= (self.expires_at - 60)

    def authorization_header(self) -> dict[str, str]:
        return {"Authorization": f"{self.token_type} {self.access_token}"}


class AuthClient(BaseApiClient):
    """Fetches and validates tokens. Token *caching* lives in the conftest fixture."""

    def fetch_client_credentials_token(self) -> Token:
        response = self.post(
            Endpoints.OAUTH_TOKEN,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            payload={
                "grant_type": "client_credentials",
                "client_id": self.settings.oauth_client_id,
                "client_secret": self.settings.oauth_client_secret,
                "scope": self.settings.oauth_scope,
            },
        )
        if response.status != 200:
            raise RuntimeError(f"Token request failed: {response.status} {response.text}")
        body = response.json()
        return Token(
            access_token=body["access_token"],
            token_type=body.get("token_type", "Bearer"),
            expires_at=time.time() + float(body.get("expires_in", 3600)),
        )

    def fetch_password_token(self) -> Token:
        response = self.post(
            Endpoints.OAUTH_TOKEN,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            payload={
                "grant_type": "password",
                "username": self.settings.test_username,
                "password": self.settings.test_password,
                "scope": self.settings.oauth_scope,
            },
        )
        if response.status != 200:
            raise RuntimeError(f"Token request failed: {response.status} {response.text}")
        body = response.json()
        return Token(
            access_token=body["access_token"],
            token_type=body.get("token_type", "Bearer"),
            expires_at=time.time() + float(body.get("expires_in", 3600)),
        )
