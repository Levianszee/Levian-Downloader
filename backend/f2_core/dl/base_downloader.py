"""BaseDownloader implementing the F2 streaming download pattern."""

from __future__ import annotations

import ipaddress
import re
import socket
from collections.abc import AsyncIterator
from urllib.parse import urlparse

import httpx

from backend.config import settings
from backend.f2_core.conf.app_config import DEFAULT_USER_AGENT


class DownloadSecurityError(ValueError):
    """Raised when a download target fails URL safety validation."""


class BaseDownloader:
    """Safe streaming proxy modeled on F2 BaseDownloader."""

    CHUNK_SIZE = 65536

    @staticmethod
    def sanitize_filename(name: str, extension: str = "mp4") -> str:
        cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._")
        if not cleaned:
            cleaned = "levian_media"
        cleaned = cleaned[:80]
        ext = re.sub(r"[^A-Za-z0-9]+", "", extension.lower()) or "mp4"
        if not cleaned.lower().endswith(f".{ext}"):
            cleaned = f"{cleaned}.{ext}"
        return cleaned

    @staticmethod
    def validate_public_http_url(raw_url: str) -> str:
        parsed = urlparse(raw_url.strip())
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise DownloadSecurityError(
                "Only public http:// and https:// media URLs are allowed."
            )

        hostname = parsed.hostname.lower()
        if hostname in {"localhost", "127.0.0.1", "0.0.0.0", "::1"}:
            raise DownloadSecurityError("Localhost targets are blocked for security.")

        try:
            infos = socket.getaddrinfo(hostname, None)
        except socket.gaierror as exc:
            raise DownloadSecurityError(
                f"Could not resolve media host '{hostname}'."
            ) from exc

        for info in infos:
            addr = info[4][0]
            ip = ipaddress.ip_address(addr)
            if (
                ip.is_private
                or ip.is_loopback
                or ip.is_link_local
                or ip.is_reserved
                or ip.is_multicast
            ):
                raise DownloadSecurityError(
                    "Private or internal network addresses are blocked."
                )

        return raw_url.strip()

    async def stream_media(self, media_url: str) -> tuple[str, AsyncIterator[bytes]]:
        """Stream a remote media asset as chunks."""
        safe_url = self.validate_public_http_url(media_url)
        client = httpx.AsyncClient(
            headers={"User-Agent": DEFAULT_USER_AGENT},
            timeout=settings.request_timeout,
            follow_redirects=True,
        )
        request = client.build_request("GET", safe_url)
        response = await client.send(request, stream=True)
        if response.status_code >= 400:
            await response.aclose()
            await client.aclose()
            raise httpx.HTTPStatusError(
                f"Upstream media returned HTTP {response.status_code}",
                request=request,
                response=response,
            )

        content_type = response.headers.get("content-type", "application/octet-stream")

        async def body_iterator() -> AsyncIterator[bytes]:
            try:
                async for chunk in response.aiter_bytes(self.CHUNK_SIZE):
                    yield chunk
            finally:
                await response.aclose()
                await client.aclose()

        return content_type, body_iterator()
