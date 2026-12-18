"""Typed base API client wrapping Playwright's APIRequestContext.

Responsibilities:
- single place where headers, timeouts and retries are applied;
- structured request/response logging with sensitive-field masking;
- latency capture exposed on the returned `ApiResponse` wrapper;
- automatic Allure/pytest-html attachment happens in `conftest.py` on failure.

Subclasses (service objects) add domain endpoints; they never touch
Playwright directly.
"""
from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from typing import Any

from playwright.sync_api import APIRequestContext, APIResponse

from config.settings import Settings
from src.utils.logger import get_logger
from src.utils.masking import mask_body, mask_headers, mask_payload


@dataclass
class ApiResponse:
    """Framework-level response wrapper: parsed body, status and latency."""

    status: int
    body: Any
    headers: dict[str, str]
    latency_ms: float
    text: str = ""

    def json(self) -> Any:
        if isinstance(self.body, (dict, list)):
            return self.body
        return json.loads(self.text or "{}")


@dataclass
class RequestContextLog:
    """Everything needed to diagnose a failed call, already masked."""

    method: str
    url: str
    headers: dict[str, str] = field(default_factory=dict)
    payload: Any = None
    status: int = 0
    latency_ms: float = 0.0
    response_body: str = ""

    def render(self) -> str:
        return json.dumps(
            {
                "method": self.method,
                "url": self.url,
                "headers": self.headers,
                "payload": self.payload,
                "status": self.status,
                "latency_ms": round(self.latency_ms, 2),
                "response_body": self.response_body,
            },
            indent=2,
            default=str,
        )


class BaseApiClient:
    """Typed HTTP client. One instance per service object."""

    def __init__(
        self,
        request_context: APIRequestContext,
        settings: Settings,
        base_url_override: str | None = None,
    ) -> None:
        self._ctx = request_context
        self.settings = settings
        self.base_url = base_url_override or settings.base_url
        self.log = get_logger(f"framework.client.{type(self).__name__}")
        self.default_headers: dict[str, str] = {
            "Accept": "application/json",
            "X-Api-Key": settings.api_key,
        }
        self.last_request_log: RequestContextLog | None = None

    # --- public HTTP verbs -------------------------------------------------
    def get(self, endpoint: str, *, headers: dict[str, str] | None = None,
            params: dict[str, Any] | None = None) -> ApiResponse:
        return self._send("GET", endpoint, headers=headers, params=params)

    def post(self, endpoint: str, *, headers: dict[str, str] | None = None,
             payload: Any = None) -> ApiResponse:
        return self._send("POST", endpoint, headers=headers, payload=payload)

    def put(self, endpoint: str, *, headers: dict[str, str] | None = None,
            payload: Any = None) -> ApiResponse:
        return self._send("PUT", endpoint, headers=headers, payload=payload)

    def patch(self, endpoint: str, *, headers: dict[str, str] | None = None,
              payload: Any = None) -> ApiResponse:
        return self._send("PATCH", endpoint, headers=headers, payload=payload)

    def delete(self, endpoint: str, *, headers: dict[str, str] | None = None) -> ApiResponse:
        return self._send("DELETE", endpoint, headers=headers)

    # --- internals -----------------------------------------------------------
    def _headers(self, extra: dict[str, str] | None) -> dict[str, str]:
        merged = dict(self.default_headers)
        if extra:
            merged.update(extra)
        return merged

    def _send(
        self,
        method: str,
        endpoint: str,
        *,
        headers: dict[str, str] | None = None,
        payload: Any = None,
        params: dict[str, Any] | None = None,
    ) -> ApiResponse:
        url = endpoint if endpoint.startswith("http") else f"{self.base_url}{endpoint}"
        merged = self._headers(headers)
        self.log.debug("%s %s payload=%s", method, url, mask_payload(payload))

        last_error: Exception | None = None
        for attempt in range(1, self.settings.max_retries + 2):
            start = time.perf_counter()
            try:
                raw: APIResponse = self._ctx.fetch(
                    url,
                    method=method,
                    headers=merged,
                    params=params,
                    data=json.dumps(payload) if payload is not None else None,
                    timeout=self.settings.request_timeout_ms,
                )
                response = ApiResponse(
                    status=raw.status,
                    body=self._parse_body(raw),
                    headers=dict(raw.headers),
                    latency_ms=(time.perf_counter() - start) * 1000,
                    text=raw.text(),
                )
                self._record(method, url, merged, payload, response)
                return response
            except Exception as exc:  # transient network failures are retried
                last_error = exc
                self.log.warning(
                    "Attempt %d/%d failed for %s %s: %s",
                    attempt, self.settings.max_retries + 1, method, url, exc,
                )
                time.sleep(self.settings.retry_backoff_seconds * attempt)

        raise RuntimeError(
            f"{method} {url} failed after {self.settings.max_retries + 1} attempts"
        ) from last_error

    def _parse_body(self, raw: APIResponse) -> Any:
        try:
            return raw.json()
        except Exception:
            return None

    def _record(
        self, method: str, url: str, headers: dict[str, str],
        payload: Any, response: ApiResponse,
    ) -> None:
        self.last_request_log = RequestContextLog(
            method=method,
            url=url,
            headers=mask_headers(headers),
            payload=mask_payload(payload),
            status=response.status,
            latency_ms=response.latency_ms,
            response_body=mask_body(response.text),
        )
        self.log.info(
            "%s %s -> %s (%.0f ms)", method, url, response.status, response.latency_ms
        )

    # --- hybrid API + UI support -------------------------------------------
    def save_storage_state(self, path: str) -> None:
        """Persist the authenticated session for reuse in UI tests."""
        self._ctx.storage_state(path=path)
