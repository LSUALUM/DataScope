"""Simple in-memory rate limiter per IP address.

Limits the number of /api/ask requests per hour to prevent abuse
on the public demo. Resets automatically as entries expire.
"""

from __future__ import annotations

import time
from collections import defaultdict


class RateLimiter:
    def __init__(self, max_requests: int = 10, window_seconds: int = 3600):
        self.max_requests = max_requests
        self.window = window_seconds
        self._requests: dict[str, list[float]] = defaultdict(list)

    def is_allowed(self, key: str) -> bool:
        now = time.time()
        # Prune expired entries
        self._requests[key] = [
            t for t in self._requests[key] if now - t < self.window
        ]
        if len(self._requests[key]) >= self.max_requests:
            return False
        self._requests[key].append(now)
        return True

    def remaining(self, key: str) -> int:
        now = time.time()
        recent = [t for t in self._requests[key] if now - t < self.window]
        return max(0, self.max_requests - len(recent))


rate_limiter = RateLimiter(max_requests=10, window_seconds=3600)
