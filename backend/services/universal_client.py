"""Async adapter for the primary universalDownloader Node.js engine."""

from __future__ import annotations

import os
from typing import Any
from urllib.parse import urlparse

import httpx

from backend.config import settings
from backend.f2_core.apps.handlers import ExtractionResult, MediaFormat
from backend.f2_core.conf.app_config import PlatformSpec


class PrimaryEngineError(RuntimeError):
    """Raised when the primary universalDownloader engine cannot fulfill a request."""


def _guess_kind_and_container(url: str, hint: str = "") -> tuple[str, str]:
    lowered = f"{url} {hint}".lower()
    if any(token in lowered for token in (".mp3", ".m4a", ".ogg", ".wav", "audio")):
        ext = "mp3" if ".mp3" in lowered or "mp3" in lowered else "m4a"
        return "audio", ext
    if any(token in lowered for token in (".jpg", ".jpeg", ".png", ".webp", "image", "photo", "thumb")):
        for ext in ("png", "webp", "jpg"):
            if f".{ext}" in lowered:
                return "image", ext
        return "image", "jpg"
    if ".webm" in lowered:
        return "video", "webm"
    return "video", "mp4"


def _is_http_url(value: Any) -> bool:
    return isinstance(value, str) and value.startswith(("http://", "https://"))


def _extract_formats_from_payload(
    payload: Any,
    spec: PlatformSpec,
) -> tuple[str | None, str | None, str | None, str | None, list[MediaFormat]]:
    """Normalize heterogeneous universalDownloader responses into Levian MediaFormat items."""
    title: str | None = None
    author: str | None = None
    thumbnail: str | None = None
    duration: str | None = None
    formats: list[MediaFormat] = []
    seen_urls: set[str] = set()

    def add_format(url: str, label: str = "", quality: str = "", kind_hint: str = "", size_label: str = "Stream") -> None:
        if not _is_http_url(url) or url in seen_urls:
            return
        seen_urls.add(url)
        kind, ext = _guess_kind_and_container(url, f"{label} {quality} {kind_hint}")
        q = quality.strip() or ("Original" if kind != "audio" else "Audio")
        final_label = label.strip() or f"{q} {ext.upper()}"
        formats.append(
            MediaFormat(
                format_id=f"ud-{len(formats) + 1}",
                label=final_label,
                kind=kind,
                container=ext,
                quality=q,
                size_label=size_label or "Stream",
                url=url,
                has_audio=kind != "image",
            )
        )

    def walk(node: Any, key_hint: str = "") -> None:
        nonlocal title, author, thumbnail, duration

        if isinstance(node, list):
            for item in node:
                walk(item, key_hint)
            return

        if isinstance(node, dict):
            # Capture metadata fields when available
            if not title:
                for k in ("title", "desc", "description", "caption", "name"):
                    if isinstance(node.get(k), str) and node[k].strip():
                        title = node[k].strip()
                        break
            if not author:
                for k in ("author", "creator", "uploader", "channel", "username", "artist"):
                    val = node.get(k)
                    if isinstance(val, str) and val.strip():
                        author = val.strip()
                        break
                    if isinstance(val, dict):
                        nested = val.get("name") or val.get("nickname") or val.get("username")
                        if isinstance(nested, str) and nested.strip():
                            author = nested.strip()
                            break
            if not thumbnail:
                for k in ("thumbnail", "thumb", "cover", "image", "poster", "picture"):
                    if _is_http_url(node.get(k)):
                        thumbnail = node[k]
                        break
            if not duration:
                for k in ("duration", "length", "duration_label"):
                    val = node.get(k)
                    if isinstance(val, (str, int, float)) and str(val).strip():
                        duration = str(val).strip()
                        break

            # Direct media object shape: {url / download_url / link, resolution / quality, format / type}
            direct = (
                node.get("download_url")
                or node.get("downloadUrl")
                or node.get("videoUrl")
                or node.get("audioUrl")
                or node.get("url")
                or node.get("link")
                or node.get("src")
            )
            if _is_http_url(direct):
                # Avoid mistaking the original webpage URL or pure thumbnail for a video stream
                parsed = urlparse(direct)
                is_page_link = any(
                    parsed.hostname and (parsed.hostname == d or parsed.hostname.endswith(f".{d}"))
                    for d in spec.domains
                ) and not any(ext in parsed.path.lower() for ext in (".mp4", ".mp3", ".m4a", ".jpg", ".png", ".webp", ".webm"))
                if not is_page_link:
                    quality = str(
                        node.get("resolution")
                        or node.get("quality")
                        or node.get("format_note")
                        or node.get("bitrate")
                        or ""
                    )
                    label = str(
                        node.get("label")
                        or node.get("format")
                        or node.get("type")
                        or key_hint
                        or ""
                    )
                    size = str(node.get("size") or node.get("filesize") or "Stream")
                    add_format(direct, label=label, quality=quality, kind_hint=key_hint, size_label=size)

            # Check named media fields
            for k, val in node.items():
                lk = k.lower()
                if lk in {"thumbnail", "thumb", "cover", "poster", "avatar", "profile"}:
                    continue
                if _is_http_url(val) and any(
                    tok in lk for tok in ("video", "audio", "mp4", "mp3", "hd", "sd", "wm", "nowm", "download", "media", "stream", "play")
                ):
                    add_format(val, label=k.replace("_", " ").title(), quality=k.upper(), kind_hint=lk)
                elif isinstance(val, (dict, list)):
                    walk(val, key_hint=k)

    walk(payload)

    # Include cover image if available and not already listed
    if thumbnail and _is_http_url(thumbnail):
        add_format(thumbnail, label="Cover Image (JPG)", quality="Original", kind_hint="image", size_label="Image")

    return title, author, thumbnail, duration, formats


class UniversalDownloaderClient:
    """HTTP client communicating with the local/remote universalDownloader Node.js service."""

    def __init__(self, base_url: str | None = None, timeout: float | None = None) -> None:
        self._explicit_base_url = base_url.rstrip("/") if base_url else None
        self.timeout = timeout or settings.primary_engine_timeout

    @property
    def base_url(self) -> str:
        if self._explicit_base_url:
            return self._explicit_base_url
        runtime_env = os.getenv("LEVIAN_PRIMARY_ENGINE_URL", "").strip()
        if runtime_env:
            return runtime_env.rstrip("/")
        return settings.primary_engine_url.rstrip("/")

    async def is_healthy(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=2.5) as client:
                response = await client.get(f"{self.base_url}/")
                return response.status_code == 200
        except httpx.HTTPError:
            return False

    async def extract(self, url: str, spec: PlatformSpec) -> ExtractionResult:
        if not spec.primary_endpoint:
            raise PrimaryEngineError(
                f"Primary engine does not register a route for {spec.name}."
            )

        endpoint = f"{self.base_url}{spec.primary_endpoint}"
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(endpoint, params={"url": url})
        except httpx.HTTPError as exc:
            raise PrimaryEngineError(
                f"Primary engine unreachable at {self.base_url}: {exc}"
            ) from exc

        if response.status_code >= 400:
            raise PrimaryEngineError(
                f"Primary engine returned HTTP {response.status_code} for {spec.name}."
            )

        try:
            body = response.json()
        except ValueError as exc:
            raise PrimaryEngineError("Primary engine returned non-JSON payload.") from exc

        if isinstance(body, dict) and body.get("success") is False:
            raise PrimaryEngineError(str(body.get("error") or "Primary extraction returned success=false"))

        data = body.get("data", body) if isinstance(body, dict) else body
        title, author, thumbnail, duration, formats = _extract_formats_from_payload(data, spec)

        # Require at least one downloadable video/audio/file stream (not only a thumbnail) to count as primary success
        has_media_stream = any(fmt.kind in {"video", "audio"} for fmt in formats)
        if not has_media_stream and not formats:
            raise PrimaryEngineError(
                f"Primary engine returned no downloadable media formats for {spec.name}."
            )

        return ExtractionResult(
            platform_id=spec.id,
            platform_name=spec.name,
            f2_app=spec.f2_app,
            source_url=url,
            title=title or f"{spec.name} Media",
            author=author or f"{spec.name} Creator",
            duration_label=duration or "Unknown",
            thumbnail_url=thumbnail,
            engine_mode="Primary Engine (universalDownloader)",
            formats=formats,
            notice=None,
        )
