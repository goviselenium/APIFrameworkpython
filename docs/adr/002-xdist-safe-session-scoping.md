# ADR 002: Sync fixtures + per-worker session scope for xdist safety

**Date:** 2026-12-18
**Status:** Accepted

## Context

Tests must run in parallel (`pytest-xdist -n auto`) and hit auth once per run, not once per test. Shared mutable state across processes is the classic failure mode.

## Decision

- Session-scoped fixtures (`settings`, `api_request_context`, `auth_headers`) are naturally **per xdist worker** in pytest — we rely on this instead of building cross-process sharing (e.g. file locks or a token broker).
- The token is fetched once per worker and cached; `Token.is_expired` (60s margin) guards long runs.
- The frozen `Settings` object is never mutated. The offline mock suite binds clients to the mock host via a `base_url_override` constructor argument, keeping config immutable.

## Alternatives rejected

- **Cross-worker token file cache**: adds lock/refresh races for negligible gain (one token request per worker is cheap).
- **Mutating settings for the mock server**: would leak the mock host into other tests in the same worker; rejected after design review.
- **Async single-process execution**: would trade xdist simplicity for asyncio fixture complexity.

## Consequences

- Parallel safety by construction; no cross-process coordination code.
- Cost: one token request per worker (N workers = N token fetches) — accepted.
