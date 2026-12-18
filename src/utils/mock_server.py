"""Lightweight in-process mock API used for offline runs and component tests.

A thread-based stdlib HTTP server implementing just enough of the users/orders
domain (plus the OAuth token endpoint) so the framework can be executed and
verified without any external service. Real-environment tests never import
this module. For stubbing *downstream* dependencies of the service under test,
use WireMock instead (see docs/CONFIG_AND_DATA.md).
"""
from __future__ import annotations

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, ClassVar
from urllib.parse import urlparse


class _MockHandler(BaseHTTPRequestHandler):
    server_version = "FrameworkMock/1.0"

    # Populated by MockAPIServer.__init__ (class attr shared per server instance)
    state: ClassVar[dict[str, Any]] = {}

    def log_message(self, *args: Any) -> None:  # silence default stderr logging
        return

    # --- helpers ---------------------------------------------------------
    def _send(self, status: int, payload: Any, latency_ms: int = 0) -> None:
        if latency_ms:
            time.sleep(latency_ms / 1000)
        if status == 204:
            # 204 No Content must carry no body; a body makes strict HTTP
            # clients (e.g. Playwright) raise a parse error and retry.
            self.send_response(status)
            self.end_headers()
            return
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length") or 0)
        if not length:
            return {}
        return json.loads(self.rfile.read(length) or b"{}")

    # --- routes ----------------------------------------------------------
    def do_POST(self) -> None:  # noqa: N802 (stdlib naming)
        path = urlparse(self.path).path
        if path == "/oauth/token":
            self._send(
                200,
                {
                    "access_token": f"mock-token-{int(time.time() * 1000)}",
                    "token_type": "Bearer",
                    "expires_in": 3600,
                },
            )
        elif path == "/api/v1/users":
            user = {"id": self._next_id("user_seq", 1000), **self._read_json()}
            self.state["users"][str(user["id"])] = user
            self._send(201, user)
        elif path == "/api/v1/orders":
            order = {
                "id": self._next_id("order_seq", 5000),
                "status": "created",
                **self._read_json(),
            }
            self.state["orders"][str(order["id"])] = order
            self._send(201, order)
        elif "/pay" in path:
            order_id = path.split("/")[4]
            order = self.state["orders"].get(order_id)
            if order is None:
                self._send(404, {"detail": "order not found"})
            else:
                order["status"] = "paid"
                self._send(200, order)
        else:
            self._send(404, {"detail": f"no route for POST {path}"})

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        parts = path.strip("/").split("/")
        if path == "/health":
            self._send(200, {"status": "ok"})
        elif parts[:3] == ["api", "v1", "users"]:
            user = self.state["users"].get(parts[3]) if len(parts) > 3 else None
            if user:
                self._send(200, user)
            elif len(parts) > 3:
                self._send(404, {"detail": "user not found"})
            else:
                self._send(200, list(self.state["users"].values()))
        elif parts[:3] == ["api", "v1", "orders"]:
            order = self.state["orders"].get(parts[3]) if len(parts) > 3 else None
            if order:
                self._send(200, order)
            elif len(parts) > 3:
                self._send(404, {"detail": "order not found"})
            else:
                self._send(200, list(self.state["orders"].values()))
        else:
            self._send(404, {"detail": f"no route for GET {path}"})

    def do_PUT(self) -> None:  # noqa: N802
        parts = urlparse(self.path).path.strip("/").split("/")
        if parts[:3] == ["api", "v1", "users"] and len(parts) == 4:
            user = self.state["users"].get(parts[3])
            if user is None:
                self._send(404, {"detail": "user not found"})
            else:
                user.update(self._read_json())
                self._send(200, user)
        else:
            self._send(404, {"detail": f"no route for PUT {self.path}"})

    def do_DELETE(self) -> None:  # noqa: N802
        parts = urlparse(self.path).path.strip("/").split("/")
        if parts[:3] == ["api", "v1", "users"] and len(parts) == 4:
            if self.state["users"].pop(parts[3], None) is None:
                self._send(404, {"detail": "user not found"})
            else:
                self._send(204, "")
        else:
            self._send(404, {"detail": f"no route for DELETE {self.path}"})

    def _next_id(self, key: str, start: int) -> int:
        seq = self.state.setdefault(key, start)
        self.state[key] = seq + 1
        return seq


class MockAPIServer:
    """Context manager running the mock API on a random free localhost port."""

    def __init__(self) -> None:
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), _MockHandler)
        self._server.daemon_threads = True
        _MockHandler.state = {"users": {}, "orders": {}}
        self._thread: threading.Thread | None = None

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self._server.server_address[1]}"

    def __enter__(self) -> MockAPIServer:
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *exc: Any) -> None:
        self._server.shutdown()
        self._server.server_close()

    # Test-side convenience access to server state
    @property
    def users(self) -> dict[str, Any]:
        return _MockHandler.state["users"]

    @property
    def orders(self) -> dict[str, Any]:
        return _MockHandler.state["orders"]
