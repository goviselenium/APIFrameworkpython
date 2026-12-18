"""Central, validated runtime configuration.

Every required setting is declared on `Settings` (a pydantic-settings BaseSettings
model) so the framework fails fast at startup on misconfiguration. Values are
loaded from the environment-specific dotenv file plus real environment variables.
"""
from __future__ import annotations

from functools import cache

from pydantic import Field, PositiveFloat, PositiveInt, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from config.environments import env_file_path, resolve_env


class Settings(BaseSettings):
    """Immutable, validated configuration for one test run."""

    model_config = SettingsConfigDict(
        env_file=env_file_path(resolve_env()),
        env_file_encoding="utf-8",
        extra="ignore",
        frozen=True,
    )

    # --- Target service ---
    base_url: str = Field(..., alias="BASE_URL", description="Root URL of the service under test")
    auth_url: str = Field(..., alias="AUTH_URL", description="OAuth2 token endpoint")
    api_key: str = Field(default="", alias="API_KEY")

    # --- Credentials (injected via env/CI secrets, never committed) ---
    oauth_client_id: str = Field(default="", alias="OAUTH_CLIENT_ID")
    oauth_client_secret: str = Field(default="", alias="OAUTH_CLIENT_SECRET")
    oauth_scope: str = Field(default="api.read api.write", alias="OAUTH_SCOPE")
    test_username: str = Field(default="", alias="TEST_USERNAME")
    test_password: str = Field(default="", alias="TEST_PASSWORD")

    # --- Behaviour ---
    request_timeout_ms: PositiveInt = Field(default=10_000, alias="REQUEST_TIMEOUT_MS")
    response_sla_ms: PositiveInt = Field(default=1_000, alias="RESPONSE_SLA_MS")
    max_retries: PositiveInt = Field(default=2, alias="MAX_RETRIES")
    retry_backoff_seconds: PositiveFloat = Field(default=0.5, alias="RETRY_BACKOFF_SECONDS")
    debug: bool = Field(default=False, alias="DEBUG")
    storage_state_path: str = Field(
        default=".auth/storage_state.json", alias="STORAGE_STATE_PATH"
    )

    @field_validator("base_url", "auth_url")
    @classmethod
    def _strip_trailing_slash(cls, value: str) -> str:
        return value.rstrip("/")

    @property
    def env(self) -> str:
        return resolve_env()


@cache
def get_settings() -> Settings:
    """Return the cached Settings singleton for the active environment."""
    return Settings()
