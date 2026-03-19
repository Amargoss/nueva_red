from __future__ import annotations

import time


class SlidingWindowRateLimiter:
    def __init__(self, per_minute: int = 60) -> None:
        self.per_minute = per_minute
        self._requests: dict[str, list[float]] = {}

    def allow(self, key: str) -> bool:
        now = time.time()
        window_start = now - 60
        items = [t for t in self._requests.get(key, []) if t >= window_start]
        if len(items) >= self.per_minute:
            self._requests[key] = items
            return False
        items.append(now)
        self._requests[key] = items
        return True
