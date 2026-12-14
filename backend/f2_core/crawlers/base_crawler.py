"""BaseCrawler implementing the F2 async HTTP client pattern."""

from __future__ import annotations

import asyncio
from typing import Any

import httpx

from backend.config import settings
from backend.f2_core.conf.app_config import DEFAULT_USER_AGENT


class CrawlerError(RuntimeError):
    """Raised when an upstream platform request fails."""


class BaseCrawler:
    """Async HTTP crawler modeled on the F2 BaseCrawler architecture."""

    def __init__(
        self,
        headers: dict[str, str] | None = None,
        timeout: float | None = None,
        max_retries: int = 2,
    ) -> None:
        self.headers = {
            "User-Agent": DEFAULT_USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        }
        if headers:
            self.headers.update(headers)
        self.timeout = timeout or settings.request_timeout
        self.max_retries = max_retries
        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self) -> "BaseCrawler":
        self._client = httpx.AsyncClient(
            headers=self.headers,
            timeout=self.timeout,
            follow_redirects=True,
        )
        return self

    async def __aexit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    async def fetch_json(self, url: str) -> dict[str, Any]:
        """Fetch JSON payload with bounded retry."""
        if self._client is None:
            raise CrawlerError("Crawler client is not initialized.")

        last_exc: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                response = await self._client.get(url)
                response.raise_for_status()
                return response.json()
            except (httpx.HTTPError, ValueError) as exc:
                last_exc = exc
                if attempt < self.max_retries:
                    await asyncio.sleep(0.35 * (attempt + 1))
        raise CrawlerError(f"Upstream JSON fetch failed: {last_exc}")

    async def fetch_text(self, url: str) -> tuple[str, str]:
        """Fetch HTML text and return (final_url, body)."""
        if self._client is None:
            raise CrawlerError("Crawler client is not initialized.")

        last_exc: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                response = await self._client.get(url)
                response.raise_for_status()
                return str(response.url), response.text
            except httpx.HTTPError as exc:
                last_exc = exc
                if attempt < self.max_retries:
                    await asyncio.sleep(0.35 * (attempt + 1))
        raise CrawlerError(f"Upstream page fetch failed: {last_exc}")
