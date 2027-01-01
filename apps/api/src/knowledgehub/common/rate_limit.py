import time

from knowledgehub.common.errors import TooManyRequests


class RateLimiter:
    """Kept in memory: enough while the API is a single process."""

    def __init__(self, limit: int, window_seconds: int) -> None:
        self._limit = limit
        self._window = window_seconds
        self._hits: dict[str, list[float]] = {}

    def check(self, key: str) -> None:
        now = time.monotonic()
        recent = [hit for hit in self._hits.get(key, []) if now - hit < self._window]
        if len(recent) >= self._limit:
            raise TooManyRequests("Bạn thao tác quá nhanh, hãy thử lại sau ít phút")
        recent.append(now)
        self._hits[key] = recent
