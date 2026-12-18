# Playwright-Python API Testing Framework

Production-ready API testing framework for microservices, built on **Playwright for Python** (`APIRequestContext`), **Pytest**, and **Pydantic v2**.

Domain modelled: E-commerce Users & Orders services (REST, OAuth2 Bearer).

## Prerequisites

- Python >= 3.11
- (For real environments) credentials for the OAuth2 token endpoint

## Setup

```bash
python -m venv env
env/Scripts/pip install -r requirements.txt      # Windows (Git Bash: ./env/Scripts/pip)
# source env/bin/activate                        # Linux/macOS
```

No browser binaries are required — the framework only uses Playwright's HTTP client.

## Environment configuration

Copy `config/.env.example` to the environment you target and fill in values:

| File | Purpose |
|---|---|
| `config/.env.dev` | Local defaults (offline mock runs work out of the box) |
| `config/.env.qa` | QA environment (fill in hosts/credentials) |
| `config/.env.staging` | Staging environment |
| `config/.env.example` | Template of every supported variable |

Secrets are never committed — inject `OAUTH_CLIENT_ID`, `OAUTH_CLIENT_SECRET`, `TEST_USERNAME`, `TEST_PASSWORD`, `API_KEY` via environment variables or CI secrets.

## Running tests

```bash
# Offline component suite (no external services needed) — runs anywhere
pytest -m component

# By suite
pytest -m smoke
pytest -m regression
pytest -m contract
pytest -m auth

# Everything, parallel, with retry and reports
pytest -n auto --reruns 1 --html=report.html --self-contained-html --junitxml=junit.xml --alluredir=allure-results

# Environment switching
pytest --env=staging -m smoke
ENV=qa pytest -m smoke

# Debug: attach request/response diagnostics even for passing tests
DEBUG=true pytest -m component
```

`pytest --env=staging` wins over `ENV=staging`, which wins over the default (`dev`).
Settings are validated by Pydantic at startup — a missing `BASE_URL` fails the run immediately.

## Reports

- `report.html` — self-contained pytest-html report (environment panel included)
- `junit.xml` — JUnit XML for CI dashboards
- `allure-results/` — generate the Allure site with `allure generate allure-results`
- On any failure, masked request/response diagnostics (method, URL, headers, payload, status, latency, body) are attached automatically to Allure and the HTML report
- `logs/api_tests.log` — rotating file log

## Quick start: write a test

```python
def test_create_user(users_client, cleanup_users):
    response = users_client.create_user(UserFactory.create_payload())
    assert_status(response, 201)
    cleanup_users(response)          # deleted automatically at teardown
    User.model_validate(response.json())   # strict contract validation
```

See `docs/TEMPLATES.md` for golden examples of every building block.

## Verification status

`pytest -m component` (10 tests) passes against the built-in mock API with zero external dependencies — including under `pytest -n auto` parallel execution and with `--env=staging` config switching.
