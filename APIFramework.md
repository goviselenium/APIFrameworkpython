You are a Principal SDET / Test Architect. Design and generate a production-ready, scalable **API Testing Framework using Playwright for Python (`pytest-playwright`) and Pytest** for testing microservices.

### Project Context
- **Service / Domain:** [e.g., E-commerce Order & Payment Microservices]
- **API Style:** [REST / GraphQL]
- **Authentication:** [e.g., OAuth 2.0 Client Credentials / Bearer JWT / API Key]
- **Target Environments:** `dev`, `staging`, `qa`
- **CI/CD Platform:** [e.g., GitHub Actions / GitLab CI / Jenkins]

---

### 1. Required Framework Features & Architecture

1. **Environment & Configuration Management**
   - Use `pydantic-settings` and `python-dotenv` with environment-specific files (`.env.dev`, `.env.staging`, `.env.qa`) and a `.env.example` template.
   - Support switching environments via CLI (e.g., `ENV=staging pytest` or `pytest --env=staging`).
   - Validate all required environment variables at startup using Pydantic so tests fail fast on misconfiguration.
   - Centralize `base_url`, timeouts, default headers, and retry settings inside `config/settings.py` and `pytest.ini` (or `pyproject.toml`).

2. **Reusable Request Client & Service Objects**
   - Wrap Playwright's `APIRequestContext` inside a clean, typed **Base API Client** (`src/clients/base_client.py`).
   - Implement domain-specific **Service Classes** (e.g., `AuthClient`, `UsersClient`, `OrdersClient`) following the Service Object Model (API equivalent of Page Object Model).
   - Provide modular **Pytest fixtures** (`conftest.py` and `src/fixtures/`) that inject initialized service clients and handle automatic setup and teardown.

3. **Authentication & Token Management**
   - Implement token fetching and caching using a **session-scoped Pytest fixture** so tests do not hit the auth endpoint on every single test case.
   - Handle automatic token refresh or expiration checks.
   - Support saving and reusing Playwright `storage_state` JSON files so API-authenticated sessions can be reused in future **hybrid API + UI** tests.

4. **Assertions, Schema & Contract Validation**
   - Validate HTTP status codes, response headers, cookies, response bodies, and response-time SLAs (e.g., `< 1000ms`).
   - Use **Pydantic v2** models (in `src/schemas/`) to enforce strict runtime JSON schema validation on API responses and provide full Python type safety.

5. **Data-Driven Testing & Test Isolation**
   - Use `Faker` inside payload factories (`src/factories/`) to generate unique, dynamic test data per test run.
   - Support data-driven tests using `@pytest.mark.parametrize` combined with external JSON/CSV datasets loaded via a utility helper.
   - Ensure full test isolation: every test creates its own prerequisites and cleans up created resources in fixture teardown (`yield` + cleanup) so tests can run safely in any order.

6. **Logging, Reporting & Failure Diagnostics**
   - Capture structured request/response details (method, URL, masked headers, payload, status, response body, latency).
   - Attach logs and payloads to **Allure** (`allure.attach`) and **pytest-html** reports **automatically only when a test fails** (via `pytest_runtest_makereport` hook) or when `DEBUG=true`.
   - Mask sensitive fields (`authorization`, `password`, `api_key`, `token`) in all logs.
   - Configure **Allure**, **JUnit XML** (for CI), and **HTML** reporting.

7. **Parallel Execution, Tagging & Retry Logic**
   - Configure parallel execution using `pytest-xdist` (`-n auto`) and ensure session-scoped resources (like auth tokens or created test data) are worker-safe.
   - Add retry support for transient network failures using `pytest-rerunfailures`.
   - Use Pytest markers (`@pytest.mark.smoke`, `@pytest.mark.regression`, `@pytest.mark.contract`, `@pytest.mark.auth`) registered in `pyproject.toml`.

8. **Mocking & CI/CD Readiness**
   - Provide a helper pattern for stubbing downstream APIs (e.g., using `WireMock` or `responses`/`respx`) for isolated component tests.
   - Include a ready-to-use CI workflow file (`.github/workflows/api-tests.yml`) that installs Python dependencies, runs `playwright install` (if needed), executes smoke/regression suites, uploads Allure/HTML/JUnit reports as artifacts, and supports manual environment dispatch.

---

### 2. Required Folder Structure

Generate the project following this modular layout:

```text
playwright-python-api-framework/
├── .github/workflows/api-tests.yml
├── config/
│   ├── settings.py
│   ├── .env.example
│   └── .env.dev
├── src/
│   ├── clients/
│   │   ├── __init__.py
│   │   ├── base_client.py
│   │   ├── auth_client.py
│   │   └── users_client.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── user_schema.py
│   ├── factories/
│   │   ├── __init__.py
│   │   └── user_factory.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── logger.py
│   │   └── data_loader.py
│   └── constants/
│       └── endpoints.py
├── tests/
│   ├── conftest.py
│   ├── smoke/
│   │   └── test_users_smoke.py
│   └── regression/
│       └── test_users_crud.py
├── data/
│   └── users_test_data.json
├── pyproject.toml
├── requirements.txt
└── README.md