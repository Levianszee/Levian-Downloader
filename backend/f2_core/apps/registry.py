"""Platform detection and F2 handler registry."""

from __future__ import annotations

from urllib.parse import urlparse

from backend.f2_core.conf.app_config import PLATFORMS, PlatformSpec


class UnsupportedPlatformError(ValueError):
    """Raised when a URL does not match any registered F2 platform."""


def normalize_url(raw_url: str) -> str:
    url = raw_url.strip()
    if not url:
        raise ValueError("Please enter a social media URL.")
    if not url.startswith(("http://", "https://")):
        url = f"https://{url}"
    parsed = urlparse(url)
    if not parsed.netloc or "." not in parsed.netloc:
        raise ValueError(
            "The URL format is invalid. Paste a complete link such as https://www.tiktok.com/..."
        )
    return url


def detect_platform(raw_url: str) -> PlatformSpec:
    """Match a URL hostname against the registered F2 platform specifications."""
    url = normalize_url(raw_url)
    host = (urlparse(url).hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]

    for spec in PLATFORMS:
        for domain in spec.domains:
            if host == domain or host.endswith(f".{domain}"):
                return spec

    supported = ", ".join(spec.name for spec in PLATFORMS)
    raise UnsupportedPlatformError(
        f"Host '{host}' is not supported yet. Supported platforms: {supported}."
    )
