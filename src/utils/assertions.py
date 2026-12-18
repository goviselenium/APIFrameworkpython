"""Reusable assertion helpers: status codes and response-time SLA."""
from __future__ import annotations

from config.settings import Settings
from src.clients.base_client import ApiResponse

RETRY_AFTER_HEADER = "Retry-After"


def assert_status(response: ApiResponse, expected: int) -> None:
    """Assert an exact HTTP status with a useful failure message."""
    if response.status != expected:
        raise AssertionError(
            f"Expected HTTP {expected}, got {response.status}. Body: {response.text[:500]}"
        )


def assert_sla(response: ApiResponse, settings: Settings) -> None:
    """Assert the response met the configured latency SLA."""
    assert response.latency_ms < settings.response_sla_ms, (
        f"Response took {response.latency_ms:.0f}ms, "
        f"SLA is {settings.response_sla_ms}ms"
    )


def assert_content_type_json(response: ApiResponse) -> None:
    content_type = response.headers.get("content-type", "")
    assert "application/json" in content_type, f"Unexpected content-type: {content_type}"
