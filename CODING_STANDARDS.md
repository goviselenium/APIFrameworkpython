# Coding Standards

## Naming and structure

| Element | Convention | Example |
|---|---|---|
| Files/modules | `snake_case.py` | `base_client.py` |
| Classes | `PascalCase`, suffix by role | `UsersClient`, `UserFactory`, `Token` |
| Functions/methods | `snake_case`, verb-first | `create_user`, `fetch_client_credentials_token` |
| Fixtures | `snake_case`, noun for what they provide | `auth_headers`, `cleanup_users` |
| Constants | `UPPER_SNAKE` | `Endpoints.OAUTH_TOKEN`, `MASK` |
| Test names | `test_<behaviour>_<expected>` | `test_get_missing_user_returns_404` |
| Schemas | `UserCreate` / `UserUpdate` / `User` (response) | strict response models forbid extras |

## Code quality rules

- **Type hints everywhere.** Public functions declare parameter and return types; `mypy` must pass (`disallow_untyped_defs`).
- **Docstrings** on every module and every public class/function: one line of *what*, plus *contract* notes (e.g. "extra fields fail validation").
- **Logging**: use `get_logger()`, never `print`. Log method/URL/status/latency at INFO, payloads at DEBUG, and only after masking.
- **Error handling**: clients raise `RuntimeError` with full context after retries are exhausted. Teardown code swallows and logs; production code does not.
- **Imports**: stdlib, third-party, local — three groups, alphabetised (ruff `I`).
- Line length 100; ruff with `E,F,I,N,W,UP,B,SIM,C4` must pass.

## Anti-patterns (do not do)

- Hardcoded secrets, URLs per test, or any `http://`/`https://` string in tests. Endpoints live in `src/constants/endpoints.py`; hosts in `config/.env.*`.
- Logging raw `Authorization` headers, passwords or tokens — always route through `src/utils/masking.py`.
- Asserting inside clients or factories. Clients transport; tests assert.
- Calling Playwright APIs outside `src/clients/base_client.py`.
- `except Exception: pass` (except the two documented reporting/teardown guards).
- Mutating the session-scoped `Settings` object (it is frozen for a reason; use `base_url_override`).
- Duplicating a helper that already exists in `src/utils/`.
- Circular imports: `schemas` and `factories` must never import from `clients` or `fixtures`.
- Sharing created resources between tests — each test creates and cleans its own data.

## Tooling

```bash
ruff check src tests          # lint
ruff format src tests         # format
mypy src                      # static types
pytest -m component           # offline correctness gate
```
