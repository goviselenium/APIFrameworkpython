"""Sensitive-data masking for logs, reports and Allure attachments.

Every place that renders a request/response for humans must pass headers and
bodies through this module first. Extending: add field names to
`SENSITIVE_KEYS`; matching is case-insensitive and substring-aware.
"""
from __future__ import annotations

import json
from typing import Any

MASK = "***MASKED***"
SENSITIVE_KEYS = (
    "authorization",
    "password",
    "api_key",
    "apikey",
    "token",
    "client_secret",
    "secret",
    "cookie",
    "set-cookie",
)


def _is_sensitive(key: str) -> bool:
    lowered = key.lower()
    return any(marker in lowered for marker in SENSITIVE_KEYS)


def mask_headers(headers: dict[str, str] | None) -> dict[str, str]:
    """Return a copy of headers with sensitive entries masked."""
    if not headers:
        return {}
    return {key: MASK if _is_sensitive(key) else value for key, value in headers.items()}


def mask_payload(payload: Any) -> Any:
    """Recursively mask sensitive keys inside dicts/lists; leave scalars alone."""
    if isinstance(payload, dict):
        return {
            key: MASK if _is_sensitive(str(key)) else mask_payload(value)
            for key, value in payload.items()
        }
    if isinstance(payload, list):
        return [mask_payload(item) for item in payload]
    return payload


def mask_body(body: str | bytes | None) -> str:
    """Mask sensitive fields in a JSON-looking body; non-JSON passes through."""
    if body is None:
        return ""
    if isinstance(body, bytes):
        body = body.decode("utf-8", errors="replace")
    try:
        return json.dumps(mask_payload(json.loads(body)), indent=2)
    except (json.JSONDecodeError, TypeError):
        return str(body)
