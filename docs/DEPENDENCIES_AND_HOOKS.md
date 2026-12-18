# Dependencies and Hooks

Shared wiring: fixtures, scopes, plugins and execution order.

## Pytest fixtures

| Name | Location | Scope / lifetime | Provides | Execution order | Consumed by |
|---|---|---|---|---|---|
| `settings` | `src/fixtures/api_clients.py` | session (per xdist worker) | validated `Settings`; aborts run on misconfig | first | all fixtures, tests |
| `api_request_context` | `src/fixtures/api_clients.py` | session (per worker) | Playwright `APIRequestContext`, disposed at session end | after settings | all clients |
| `auth_headers` | `src/fixtures/api_clients.py` | session (per worker) | `{"Authorization": "Bearer ..."}`, fetched once per worker; fail-fast on real envs without creds | after context | `users_client`, `orders_client` |
| `users_client` | `src/fixtures/api_clients.py` | function | `UsersClient` with bearer header | per test | smoke/regression/contract/auth tests |
| `orders_client` | `src/fixtures/api_clients.py` | function | `OrdersClient` with bearer header | per test | order tests |
| `cleanup_users` | `src/fixtures/api_clients.py` | function | `register(response) -> id`; deletes all registered users at teardown | yields around test | isolation-dependent tests |
| `unauthenticated_users_client` | `src/fixtures/api_clients.py` | function | client without bearer | per test | auth-negative tests |
| `mock_api` | `src/fixtures/api_clients.py` | function | factory: `mock_api(ClientClass)`; `.server` for state inspection; per-client `base_url_override`, never mutates settings | per test | component suite |

## Pytest hooks (tests/conftest.py)

| Hook | When it runs | What it does |
|---|---|---|
| `pytest_addoption` | startup | registers `--env {dev,qa,staging}` |
| `pytest_configure` | startup | resolves env, sets `ENV`, registers markers |
| `pytest_runtest_makereport` (wrapper) | after each test phase | on failure (or `DEBUG=true`): renders masked `last_request_log` from each client fixture, attaches to Allure (`failure-diagnostics`) and pytest-html |

## Plugins

| Plugin | Used for | Config |
|---|---|---|
| `pytest-xdist` | `-n auto` parallel workers; session fixtures are per-worker, so no shared state | CLI flag only |
| `pytest-rerunfailures` | `--reruns N` retry of transient failures at test level (client-level transport retries complement this) | CLI/CI |
| `pytest-html` | self-contained HTML report; environment panel via `pytest_html_results_summary` | CLI |
| `allure-pytest` | `--alluredir=allure-results`; attachments for diagnostics | CLI |
| `pytest-playwright` | installed for parity with hybrid API+UI runs (browser fixtures available but unused by API tests) | — |

## Marker suite map

| Marker | Suite | Runs when |
|---|---|---|
| `component` | `tests/component/` | every commit, offline (mock API) |
| `smoke` | `tests/smoke/` | every commit against a real env |
| `regression` | `tests/regression/` | scheduled/nightly, full CRUD + data-driven |
| `contract` | `tests/contract/` | scheduled/nightly, strict schema checks |
| `auth` | `tests/auth/` | scheduled/nightly, authn/authz behaviour |
