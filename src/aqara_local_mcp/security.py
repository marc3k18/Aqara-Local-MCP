"""HTTP transport protection: bearer token and IP allow-list.

Used only in HTTP mode. The stdio mode opens no network port at all.
"""

from __future__ import annotations

import hmac
import ipaddress
import json
import logging
import secrets

_LOGGER = logging.getLogger(__name__)


def generate_token() -> str:
    """A random 256-bit token, URL-safe."""
    return secrets.token_urlsafe(32)


class GuardMiddleware:
    """ASGI middleware that refuses any HTTP request without the right
    ``Authorization: Bearer <token>`` header or from an IP outside the
    allow-list. The token comparison is constant-time.
    """

    def __init__(self, app, *, token: str, allowed_ips: list[str]) -> None:
        if not token:
            raise ValueError("an HTTP token is required")
        self._app = app
        self._token = token.encode()
        self._networks = [ipaddress.ip_network(n, strict=False) for n in allowed_ips]

    def _ip_allowed(self, client: tuple[str, int] | None) -> bool:
        if not self._networks:
            return True
        if not client:
            return False
        try:
            ip = ipaddress.ip_address(client[0])
        except ValueError:
            return False
        return any(ip in net for net in self._networks)

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self._app(scope, receive, send)
            return
        client = scope.get("client")
        if not self._ip_allowed(client):
            _LOGGER.warning("refused request from %s (IP not allowed)", client and client[0])
            await _deny(send, 403, "forbidden")
            return
        header = b""
        for name, value in scope.get("headers") or []:
            if name == b"authorization":
                header = value
                break
        expected = b"Bearer " + self._token
        if not hmac.compare_digest(header, expected):
            _LOGGER.warning("refused request from %s (bad or missing token)", client and client[0])
            await _deny(send, 401, "unauthorized")
            return
        await self._app(scope, receive, send)


async def _deny(send, status: int, message: str) -> None:
    body = json.dumps({"error": message}).encode()
    headers = [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]
    if status == 401:
        headers.append((b"www-authenticate", b'Bearer realm="aqara-local-mcp"'))
    await send({"type": "http.response.start", "status": status, "headers": headers})
    await send({"type": "http.response.body", "body": body})


def redact(text: str, *secrets_: str) -> str:
    """Replace every non-empty secret in ``text`` by asterisks."""
    for value in secrets_:
        if value and len(value) >= 4:
            text = text.replace(value, "***")
    return text


class RedactingFilter(logging.Filter):
    """Logging filter that masks the Aqara password and tokens in every record."""

    def __init__(self, *secrets_: str) -> None:
        super().__init__()
        self._secrets = [s for s in secrets_ if s and len(s) >= 4]

    def add(self, value: str) -> None:
        if value and len(value) >= 4 and value not in self._secrets:
            self._secrets.append(value)

    def filter(self, record: logging.LogRecord) -> bool:
        if not self._secrets:
            return True
        try:
            message = record.getMessage()
        except Exception:  # noqa: BLE001
            return True
        masked = redact(message, *self._secrets)
        if masked != message:
            record.msg = masked
            record.args = ()
        return True
