"""Repeated failed sign-ins from one address are limited by rate (in memory, per process)."""

import threading
import time
from collections import defaultdict, deque

from fastapi import Request

from app.core.config import get_settings
from app.core.errors import ProblemError


class FailureLimiter:
    def __init__(self) -> None:
        self._failures: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def _recent(self, key: str, now: float, window: int) -> deque[float]:
        q = self._failures[key]
        while q and now - q[0] > window:
            q.popleft()
        return q

    def check(self, key: str) -> None:
        """Raises 429 when the address has used up its failed attempts in the window."""
        s = get_settings()
        now = time.monotonic()
        with self._lock:
            q = self._recent(key, now, s.login_window_seconds)
            if len(q) >= s.login_max_failures:
                retry = max(1, int(s.login_window_seconds - (now - q[0])))
                raise ProblemError(
                    429,
                    "too_many_attempts",
                    "Too many failed sign-in attempts. Try again later.",
                    headers={"Retry-After": str(retry)},
                )

    def record_failure(self, key: str) -> None:
        with self._lock:
            self._failures[key].append(time.monotonic())

    def reset(self, key: str) -> None:
        with self._lock:
            self._failures.pop(key, None)

    def clear(self) -> None:
        with self._lock:
            self._failures.clear()


login_limiter = FailureLimiter()


def client_address(request: Request) -> str:
    """The address the limit counts: the connection address, or with trusted proxies the one they report."""
    n = get_settings().trusted_proxy_count
    forwarded = [
        p.strip() for p in request.headers.get("x-forwarded-for", "").split(",") if p.strip()
    ]
    if n > 0 and len(forwarded) >= n:
        return forwarded[-n]
    return request.client.host if request.client else "unknown"
