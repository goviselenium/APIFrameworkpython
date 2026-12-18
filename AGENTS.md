# AGENTS.md — rulebook for AI sessions extending this framework

Read this before generating or modifying any file in this repository.

## Mandatory conventions

1. **Service objects** extend `src/clients/base_client.py:BaseApiClient`. Never call Playwright directly in a service object or test. Endpoints come from `src/constants/endpoints.py` — no URL string literals elsewhere.
2. **Request/response contracts** are Pydantic v2 models in `src/schemas/`. Response models use `model_config = ConfigDict(extra="forbid")`. Request factories use the `*Create`/`*Update` variants.
3. **New payloads** are generated in `src/factories/` with Faker and must be unique per call (uuid suffix on unique fields).
4. **Fixtures** live in `src/fixtures/api_clients.py` and are re-exported by `tests/conftest.py`. Scopes: `settings`/`api_request_context`/`auth_headers` = session (per xdist worker); clients and `cleanup_users` = function.
5. **New domain resource** checklist: endpoints -> schemas -> factory -> client -> fixture (if needed) -> tests in the matching suite -> update `docs/FRAMEWORK_REFERENCE.md`.
6. **Masking**: anything rendered for humans passes through `src/utils/masking.py`. Add new sensitive field names to `SENSITIVE_KEYS`.
7. **Tests** never mutate `Settings`. To hit a different host use the `mock_api` fixture / `base_url_override`.
8. **Cleanup**: any resource a test creates is registered via `cleanup_users` (or an equivalent registry fixture) and removed in teardown.
9. **Markers**: every test file declares its suite marker (`smoke`, `regression`, `contract`, `auth`, `component`); markers are registered in `pyproject.toml`.
10. **Style**: type hints required; ruff + mypy clean; docstrings on public members; logging via `get_logger` only.

## Verification commands (all must pass before finishing)

```bash
ruff check src tests
mypy src
pytest -m component        # must be fully green offline
```

## Do not

- Add real credentials anywhere in the repo (secrets come from env/CI).
- Introduce new top-level folders outside the layout in `README.md`.
- Bypass `BaseApiClient` for HTTP calls, including health checks.
- Change session-scoped fixture semantics without updating `docs/DEPENDENCIES_AND_HOOKS.md`.
