# Architecture

## Pattern choice: layered Service Object Model over a raw-client approach

The framework is a **layered, modular test framework** using the **Service Object Model** (the API equivalent of the Page Object Model), executed **synchronously** via Playwright's `APIRequestContext`.

**Why not alternatives:**

| Alternative | Why rejected |
|---|---|
| Raw `requests`/`httpx` in tests | No central place for headers, retries, masking, latency capture; every test duplicates plumbing |
| Page Object Model naming (POM) | Misleading for APIs; "Service Object" maps to service boundaries |
| Async (`pytest-asyncio` + `playwright.async_api`) | Pytest fixtures, xdist and the reporting hooks are simpler sync; API testing gains nothing from concurrency inside one test (parallelism is handled by xdist across tests) |
| One god-client per service with inline assertions | Assertions belong in tests/schemas; clients only transport |

Layers (dependencies point downward only):

```text
tests/            assertions + orchestration only, zero HTTP plumbing
src/fixtures/     pytest wiring: scopes, token cache, cleanup registries
src/clients/      BaseApiClient (transport) + per-service service objects
src/schemas/      Pydantic v2 request/response contracts (extra="forbid")
src/factories/    Faker-backed unique payload builders
src/utils/        logger, masking, data_loader, assertions, mock server
config/           pydantic-settings Settings + per-env dotenv files
```

## Directory map

| Path | Responsibility |
|---|---|
| `config/settings.py` | Validated runtime config (fail-fast), cached singleton |
| `config/environments.py` | `--env` / `ENV` resolution and dotenv file selection |
| `src/clients/base_client.py` | Transport: verbs, retries, timeout, latency, masked logging, `ApiResponse`/`RequestContextLog` |
| `src/clients/{auth,users,orders}_client.py` | Domain endpoints; never touch Playwright directly |
| `src/schemas/` | Pydantic v2 models; `User`/`Order` forbid extra fields (contract tests) |
| `src/factories/` | Unique schema-valid payloads (`UserFactory`, `OrderFactory`) |
| `src/fixtures/api_clients.py` | All pytest fixtures and their scopes |
| `src/utils/masking.py` | Single source of truth for sensitive-field masking |
| `src/utils/mock_server.py` | In-process mock API for offline/component runs |
| `tests/conftest.py` | CLI option, markers, failure-diagnostics hook |
| `tests/{smoke,regression,contract,auth,component}/` | Suites by purpose |

## Lifecycle and state flow

```text
pytest start
  -> pytest_configure (conftest): resolve ENV, register markers
  -> collection: factories/datasets load payloads (no HTTP)
  -> test setup:
       settings (session)      validated once per worker; bad config = instant abort
       api_request_context (session, per xdist worker)  one Playwright context
       auth_headers (session, per worker)               one token fetch, cached
       users_client / orders_client (function)          per-test client + bearer
       cleanup_users (function)                         registers created ids
  -> test call: client._send builds URL, merges headers, fetches with timeout,
       retries on transport exceptions (exponential-ish backoff), records masked log
  -> assertions: status/SLA/content-type helpers + Pydantic model_validate
  -> teardown: cleanup fixture deletes created resources; context disposed at session end
  -> on failure: pytest_runtest_makereport attaches masked diagnostics to
       Allure + pytest-html (only for failures, or always when DEBUG=true)
```

State rules:

- Session-scoped state (token, request context) is **per xdist worker**, so workers never share mutable state.
- The frozen `Settings` object is never mutated; the mock suite uses per-client `base_url_override` instead.
- Test isolation: every test creates its own prerequisites and registers them for teardown; tests run safely in any order and in parallel.
