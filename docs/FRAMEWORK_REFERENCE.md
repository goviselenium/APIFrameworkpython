# Framework Reference

Function-by-function catalog of every reusable module.

## `config/settings.py`

| Function / Class | Purpose | Inputs | Output | Side effects | Example |
|---|---|---|---|---|---|
| `Settings(BaseSettings)` | Validated runtime config; env-specific dotenv + real env vars; frozen | env vars / dotenv file | `Settings` instance | raises `ValidationError` at startup on misconfig | `settings.base_url` |
| `get_settings()` | Cached singleton accessor | — | `Settings` | caches per process | `settings = get_settings()` |

## `config/environments.py`

| Function | Purpose | Inputs | Output | Side effects |
|---|---|---|---|---|
| `resolve_env(cli_env)` | Validate active env (`--env` > `ENV` > `dev`) | `str \| None` | `"dev" \| "qa" \| "staging"` | raises `ValueError` on unknown env |
| `env_file_path(env)` | Path of `config/.env.<env>` | `str` | `str` | — |

## `src/clients/base_client.py`

| Function / Class | Purpose | Inputs | Output | Side effects | Example |
|---|---|---|---|---|---|
| `ApiResponse` | Response wrapper: `status`, parsed `body`, `headers`, `latency_ms`, `text`, `.json()` | — | dataclass | — | `resp.json()["id"]` |
| `RequestContextLog.render()` | Masked, JSON-serialised diagnostics of the last call | — | `str` | — | attached to reports on failure |
| `BaseApiClient.__init__(ctx, settings, base_url_override=None)` | Construct client | context, settings, optional host override | — | — | `UsersClient(ctx, s, base_url_override="http://...")` |
| `BaseApiClient.get/post/put/patch/delete(endpoint, ...)` | Typed HTTP verbs with retry, timeout, latency capture | endpoint, `headers`, `payload`, `params` | `ApiResponse` | logs (masked); sets `last_request_log`; retries on transport errors | `client.post(Endpoints.USERS, payload=body)` |
| `BaseApiClient.save_storage_state(path)` | Persist authenticated session for hybrid API+UI reuse | path `str` | — | writes JSON file | `client.save_storage_state(".auth/state.json")` |

## `src/clients/auth_client.py`

| Function / Class | Purpose | Inputs | Output | Side effects |
|---|---|---|---|---|
| `Token` | Token value object with `is_expired` (60s safety margin) and `authorization_header()` | — | dataclass | — |
| `AuthClient.fetch_client_credentials_token()` | OAuth2 client-credentials grant | settings creds | `Token` | POSTs to `Endpoints.OAUTH_TOKEN`; raises on non-200 |
| `AuthClient.fetch_password_token()` | OAuth2 password grant | settings creds | `Token` | same |

## `src/clients/users_client.py` / `orders_client.py`

| Function | Purpose | Inputs | Output |
|---|---|---|---|
| `set_token(header)` | Attach bearer header to the client | `dict[str, str]` | `self` (chainable) |
| `UsersClient.create_user(payload)` / `get_user(id)` / `list_users()` / `update_user(id, payload)` / `delete_user(id)` | Users CRUD | `UserCreate`/`UserUpdate` or dict, id | `ApiResponse` |
| `OrdersClient.create_order(payload)` / `get_order(id)` / `pay_order(id)` | Orders lifecycle | `OrderCreate` or dict, id | `ApiResponse` |

## `src/schemas/`

| Class | Purpose | Notes |
|---|---|---|
| `UserCreate`, `UserUpdate` | Request payloads | validated (email, role enum) |
| `User` | Strict response model | `extra="forbid"` — unknown API fields fail contract tests |
| `OrderItem`, `OrderCreate`, `Order` | Order domain | same pattern |

## `src/factories/`

| Function | Purpose | Output | Notes |
|---|---|---|---|
| `UserFactory.create_payload(**overrides)` | Unique valid user payload | `UserCreate` | uuid-suffixed email; overrides via `model_copy(update=...)` |
| `UserFactory.update_payload(**overrides)` | Valid partial update | `UserUpdate` | |
| `UserFactory.invalid_email_payload()` | Negative-test payload | `dict` | fails `UserCreate` validation by design |
| `OrderFactory.item(**overrides)` / `OrderFactory.create_payload(user_id, ...)` | Order payloads | `OrderItem` / `OrderCreate` | random SKUs/prices |

## `src/utils/`

| Function | Purpose | Inputs | Output |
|---|---|---|---|
| `logger.get_logger(name)` | Console + rotating-file logger | name `str` | `logging.Logger` |
| `masking.mask_headers(headers)` | Mask sensitive header values | dict | masked dict |
| `masking.mask_payload(payload)` | Recursively mask sensitive keys | any | masked structure |
| `masking.mask_body(body)` | Mask a JSON body string | `str \| bytes \| None` | masked `str` |
| `data_loader.load_dataset(filename, key=None)` | Load JSON/CSV dataset from `data/` | filename, optional key for multi-list JSON | `list[dict]` |
| `assertions.assert_status(resp, expected)` | Exact status assertion with body in message | `ApiResponse`, int | raises `AssertionError` |
| `assertions.assert_sla(resp, settings)` | Latency < `RESPONSE_SLA_MS` | `ApiResponse`, settings | raises `AssertionError` |
| `assertions.assert_content_type_json(resp)` | Content-type check | `ApiResponse` | raises `AssertionError` |
| `mock_server.MockAPIServer` | In-process mock users/orders/OAuth API on a free port | context manager | `.base_url`, `.users`, `.orders` |
