# ADR 001: Playwright APIRequestContext instead of requests/httpx

**Date:** 2026-12-18
**Status:** Accepted

## Context

The framework must support REST microservice testing today and hybrid API + UI testing (reusing authenticated sessions, storage_state, traces) soon, with one dependency stack and consistent reporting.

## Decision

Use Playwright for Python's `APIRequestContext` (sync API) as the sole transport, wrapped by `BaseApiClient`.

## Alternatives rejected

- **`requests`/`httpx`**: mature and lightweight, but a second stack would be needed for UI later; no built-in storage_state/tracing concept; timeout/retry semantics would be hand-rolled anyway.
- **`respx`-based mocking**: tied to httpx; we mock at the server boundary (in-process mock server / WireMock) instead, which also works for hybrid tests.

## Consequences

- One dependency stack for API and UI; `storage_state` reuse for hybrid tests is a one-liner (`save_storage_state`).
- Playwright's HTTP client is stricter (rejects protocol-invalid responses), which is desirable for a test tool.
- Heavier install than `requests` (acceptable: browser binaries are not required for API-only runs).
