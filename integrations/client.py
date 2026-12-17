"""Generic HTTP client: timeout, retries with backoff, error wrapping, small TTL cache."""
import logging
import time
import httpx

log = logging.getLogger("integrations")


class ApiError(Exception):
    """Raised when a third-party API fails after all retries."""


class ApiClient:
    def __init__(self, base_url: str, timeout: float = 10, retries: int = 3,
                 backoff: float = 0.5, cache_ttl: float = 60, transport=None):
        self.http = httpx.Client(base_url=base_url, timeout=timeout, transport=transport)
        self.retries, self.backoff, self.cache_ttl = retries, backoff, cache_ttl
        self._cache: dict[tuple, tuple[float, dict]] = {}

    def get_json(self, path: str, params: dict | None = None) -> dict:
        key = (path, tuple(sorted((params or {}).items())))
        hit = self._cache.get(key)
        if hit and time.time() - hit[0] < self.cache_ttl:
            return hit[1]
        last: Exception | None = None
        for attempt in range(1, self.retries + 1):
            try:
                r = self.http.get(path, params=params)
                if r.status_code >= 500:
                    raise httpx.HTTPStatusError("server error", request=r.request, response=r)
                r.raise_for_status()
                data = r.json()
                self._cache[key] = (time.time(), data)
                return data
            except (httpx.TransportError, httpx.HTTPStatusError, ValueError) as exc:
                last = exc
                log.warning("attempt %s/%s failed for %s: %s", attempt, self.retries, path, exc)
                if attempt < self.retries:
                    time.sleep(self.backoff * attempt)
        raise ApiError(f"{path} failed after {self.retries} attempts: {last}")
