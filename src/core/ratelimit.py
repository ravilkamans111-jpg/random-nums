"""Lightweight in-memory, per-IP sliding-window rate limiter.

Suitable for a single-process deployment. For multiple replicas move the
counter to Redis — the middleware interface stays the same.
"""

from __future__ import annotations

import time
from collections import defaultdict, deque
from threading import Lock

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

_WINDOW_SECONDS = 60.0

# Paths that must never be throttled (health probes, API docs).
_EXEMPT_PREFIXES = ("/api/health", "/api/docs", "/api/redoc", "/api/openapi.json")


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, *, limit_per_minute: int) -> None:
        super().__init__(app)
        self._limit = limit_per_minute
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def _client_ip(self, request: Request) -> str:
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.client.host if request.client else "unknown"

    def _allowed(self, ip: str) -> bool:
        now = time.monotonic()
        with self._lock:
            bucket = self._hits[ip]
            while bucket and now - bucket[0] > _WINDOW_SECONDS:
                bucket.popleft()
            if len(bucket) >= self._limit:
                return False
            bucket.append(now)
            return True

    async def dispatch(self, request: Request, call_next):
        if request.url.path.startswith(_EXEMPT_PREFIXES):
            return await call_next(request)

        if not self._allowed(self._client_ip(request)):
            return JSONResponse(
                status_code=429,
                headers={"Retry-After": "60"},
                content={
                    "error": {
                        "code": "rate_limited",
                        "message": "Слишком много запросов, попробуйте позже",
                        "detail": {"limit_per_minute": self._limit},
                    }
                },
            )

        return await call_next(request)
