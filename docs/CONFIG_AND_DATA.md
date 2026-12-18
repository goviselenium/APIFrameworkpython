# Configuration and Data

## Environment switching

Resolution order: `pytest --env=<name>` > `ENV=<name>` environment variable > `default_env` in `pyproject.toml` (`dev`).

| Active env | Config file loaded | Current contents |
|---|---|---|
| `dev` | `config/.env.dev` | Local defaults; offline mock runs work with no edits |
| `qa` | `config/.env.qa` | Placeholder hosts — fill in |
| `staging` | `config/.env.staging` | Placeholder hosts — fill in |

All values are declared on `config/settings.py:Settings` (pydantic-settings, frozen). A missing `BASE_URL` or an invalid value aborts the run at startup. Real environment variables override dotenv values, which is how CI injects secrets.

## Configuration reference

| Variable | Meaning | Secret? |
|---|---|---|
| `BASE_URL` | Root URL of the service under test | no |
| `AUTH_URL` | OAuth2 token endpoint | no |
| `API_KEY` | Static key sent as `X-Api-Key` | yes |
| `OAUTH_CLIENT_ID` / `OAUTH_CLIENT_SECRET` / `OAUTH_SCOPE` | client-credentials grant | yes |
| `TEST_USERNAME` / `TEST_PASSWORD` | password grant (alternative) | yes |
| `REQUEST_TIMEOUT_MS` | per-request timeout | no |
| `RESPONSE_SLA_MS` | latency SLA used by `assert_sla` | no |
| `MAX_RETRIES` / `RETRY_BACKOFF_SECONDS` | transport retry policy | no |
| `DEBUG` | attach diagnostics even for passing tests | no |
| `STORAGE_STATE_PATH` | where `save_storage_state` writes | no |

## Secret injection

- Local: real environment variables (not the dotenv files, which are committed).
- CI: GitHub Actions secrets (`OAUTH_CLIENT_ID`, `OAUTH_CLIENT_SECRET`, `TEST_USERNAME`, `TEST_PASSWORD`, `API_KEY`) mapped in `.github/workflows/api-tests.yml`.
- Rule: no secret value is ever written to a committed file; logs and reports always mask via `src/utils/masking.py`.

## Test data

- `data/users_test_data.json` — external datasets for `@pytest.mark.parametrize` (keys: `users`, `invalid_users`). Load with `load_dataset("users_test_data.json", key="users")`. CSV is equally supported.
- Dynamic data comes from `src/factories/` (Faker) — unique per call, safe under `-n auto`.
- Runtime artifacts: `logs/` (rotating log), `.auth/storage_state.json` (hybrid UI sessions), `allure-results/`, `report.html`, `junit.xml` — all gitignored.

## Mocking

Two distinct patterns:

1. **Component/offline testing of this framework** — `src/utils/mock_server.py` runs an in-process users/orders/OAuth API. The `mock_api` fixture binds clients to it via `base_url_override` without touching session settings, so it is xdist-safe. Used by `tests/component/` so the suite runs anywhere.
2. **Stubbing downstream dependencies of the real service under test** — run WireMock standalone (e.g. `docker run -p 8080:8080 wiremock/wiremock`) and point a `.env` profile's `BASE_URL` at it; stub mappings live outside this repo. Prefer this when the service-under-test itself must be real.
