"""Reusable HTTP client with retry, rate-limit handling, and pagination."""

from __future__ import annotations

import time
from typing import Any

import httpx

from app.utils.logging import get_logger

log = get_logger(__name__)

DEFAULT_TIMEOUT = 30.0
MAX_RETRIES = 3
BACKOFF_BASE = 2.0


class APIClient:
    """HTTP client with automatic retry and rate-limit backoff.

    Usage:
        client = APIClient(base_url="https://api.example.com", headers={"Authorization": "Bearer ..."})
        data = client.get("/endpoint", params={"page": 1})
    """

    def __init__(
        self,
        base_url: str,
        headers: dict[str, str] | None = None,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = MAX_RETRIES,
    ):
        self.base_url = base_url.rstrip("/")
        self.max_retries = max_retries
        self._client = httpx.Client(
            base_url=self.base_url,
            headers=headers or {},
            timeout=timeout,
        )

    def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        """GET with retry and rate-limit handling. Returns parsed JSON."""
        return self._request("GET", path, params=params)

    def post(self, path: str, json: Any = None, params: dict[str, Any] | None = None) -> Any:
        """POST with retry. Returns parsed JSON."""
        return self._request("POST", path, params=params, json=json)

    def _request(self, method: str, path: str, **kwargs) -> Any:
        for attempt in range(1, self.max_retries + 1):
            try:
                resp = self._client.request(method, path, **kwargs)

                if resp.status_code == 429:
                    wait = BACKOFF_BASE**attempt
                    retry_after = resp.headers.get("Retry-After")
                    if retry_after:
                        wait = float(retry_after)
                    log.warning(f"Rate limited, waiting {wait:.1f}s (attempt {attempt})")
                    time.sleep(wait)
                    continue

                resp.raise_for_status()
                return resp.json()

            except httpx.HTTPStatusError:
                if attempt == self.max_retries:
                    raise
                wait = BACKOFF_BASE**attempt
                log.warning(f"HTTP {resp.status_code}, retrying in {wait:.1f}s")
                time.sleep(wait)

            except httpx.RequestError as e:
                if attempt == self.max_retries:
                    raise
                wait = BACKOFF_BASE**attempt
                log.warning(f"Request error: {e}, retrying in {wait:.1f}s")
                time.sleep(wait)

        return None

    def paginate(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        results_key: str = "results",
        next_url_key: str = "next_url",
    ) -> list[Any]:
        """Auto-paginate through all pages. Returns combined results list."""
        all_results = []
        params = params or {}

        while True:
            data = self.get(path, params=params)
            if data is None:
                break

            results = data.get(results_key, [])
            all_results.extend(results)

            next_url = data.get(next_url_key)
            if not next_url or not results:
                break

            # Parse next_url for cursor/params
            if "?" in next_url:
                from urllib.parse import parse_qs, urlparse
                parsed = urlparse(next_url)
                path = parsed.path
                params = {k: v[0] for k, v in parse_qs(parsed.query).items()}
            else:
                break

        return all_results

    def close(self):
        self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
