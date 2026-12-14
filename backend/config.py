"""Application metadata and runtime configuration for Levian Downloader."""

from __future__ import annotations

import os
from dataclasses import dataclass, field


def _resolve_primary_engine_url() -> str:
    explicit = os.getenv("LEVIAN_PRIMARY_ENGINE_URL", "").strip()
    if explicit:
        return explicit.rstrip("/")
    vercel_url = os.getenv("VERCEL_URL", "").strip()
    if vercel_url:
        return f"https://{vercel_url.rstrip('/')}/engine"
    return "http://127.0.0.1:3000"


@dataclass(frozen=True)
class AppSettings:
    app_name: str = os.getenv("LEVIAN_APP_NAME", "Levian Downloader")
    short_name: str = "Levian"
    tagline: str = "Download Anything. Effortlessly."
    category: str = "Multi-Platform Social Media Downloader"
    description: str = (
        "One platform. Multiple social networks. Download your favorite content with ease."
    )
    version: str = "2.1.0"
    architecture: str = "Primary universalDownloader + Backup F2"
    primary_engine_url: str = field(default_factory=_resolve_primary_engine_url)
    primary_engine_timeout: float = float(
        os.getenv("LEVIAN_PRIMARY_TIMEOUT", "18")
    )
    environment: str = os.getenv("LEVIAN_ENV", "production")
    host: str = os.getenv("LEVIAN_HOST", "0.0.0.0")
    port: int = int(os.getenv("LEVIAN_PORT", "8000"))
    request_timeout: float = float(os.getenv("LEVIAN_REQUEST_TIMEOUT", "20"))
    f2_concurrency: int = int(os.getenv("LEVIAN_F2_CONCURRENCY", "4"))
    cors_origins: list[str] = field(
        default_factory=lambda: [
            origin.strip()
            for origin in os.getenv("LEVIAN_CORS_ORIGINS", "*").split(",")
            if origin.strip()
        ]
    )


settings = AppSettings()
