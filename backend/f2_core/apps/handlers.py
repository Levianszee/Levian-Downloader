"""F2 multi-platform extraction handlers for Levian Downloader."""

from __future__ import annotations

import asyncio
import html
import importlib.util
import re
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote_plus

from backend.f2_core.apps.registry import detect_platform, normalize_url
from backend.f2_core.conf.app_config import PlatformSpec
from backend.f2_core.crawlers.base_crawler import BaseCrawler, CrawlerError


@dataclass
class MediaFormat:
    format_id: str
    label: str
    kind: str  # "video" | "audio" | "image"
    container: str
    quality: str
    size_label: str
    url: str
    has_audio: bool = True


@dataclass
class ExtractionResult:
    platform_id: str
    platform_name: str
    f2_app: str
    source_url: str
    title: str
    author: str
    duration_label: str
    thumbnail_url: str | None
    engine_mode: str
    formats: list[MediaFormat]
    notice: str | None = None


def _extract_meta(page_html: str, prop: str) -> str | None:
    patterns = (
        rf'<meta[^>]+(?:property|name)=["\']{re.escape(prop)}["\'][^>]+content=["\']([^"\']+)["\']',
        rf'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\']{re.escape(prop)}["\']',
    )
    for pattern in patterns:
        match = re.search(pattern, page_html, flags=re.IGNORECASE)
        if match:
            return html.unescape(match.group(1)).strip()
    return None


def _extract_title(page_html: str) -> str | None:
    match = re.search(r"<title[^>]*>(.*?)</title>", page_html, flags=re.IGNORECASE | re.DOTALL)
    if not match:
        return None
    return html.unescape(re.sub(r"\s+", " ", match.group(1))).strip()


def _format_duration(seconds: Any) -> str:
    try:
        total = int(float(seconds))
    except (TypeError, ValueError):
        return "Unknown"
    if total <= 0:
        return "Unknown"
    mins, secs = divmod(total, 60)
    hours, mins = divmod(mins, 60)
    if hours:
        return f"{hours}:{mins:02d}:{secs:02d}"
    return f"{mins}:{secs:02d}"


def _format_bytes(num_bytes: Any) -> str:
    try:
        size = float(num_bytes)
    except (TypeError, ValueError):
        return "Stream"
    if size <= 0:
        return "Stream"
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


class F2ExtractionHandler:
    """Dispatches URL extraction through the F2 architecture.

    Resolution order:
    1. Native yt-dlp / f2 extractor if installed in the Python environment.
    2. F2 BaseCrawler live oEmbed + OpenGraph extraction for public URLs.
    """

    def __init__(self) -> None:
        self.has_f2 = bool(importlib.util.find_spec("f2"))
        self.has_ytdlp = bool(importlib.util.find_spec("yt_dlp"))

    async def extract(self, raw_url: str) -> ExtractionResult:
        url = normalize_url(raw_url)
        spec = detect_platform(url)

        if self.has_ytdlp:
            try:
                return await self._extract_with_ytdlp(url, spec)
            except Exception:
                # Fall through to BaseCrawler metadata resolution if yt-dlp fails.
                pass

        return await self._extract_with_crawler(url, spec)

    async def _extract_with_ytdlp(self, url: str, spec: PlatformSpec) -> ExtractionResult:
        import yt_dlp  # type: ignore[import-not-found]

        def _run() -> dict[str, Any]:
            opts = {
                "quiet": True,
                "no_warnings": True,
                "skip_download": True,
                "noplaylist": True,
            }
            with yt_dlp.YoutubeDL(opts) as ydl:
                return ydl.extract_info(url, download=False)

        info = await asyncio.to_thread(_run)
        raw_formats = info.get("formats") or []
        formats: list[MediaFormat] = []
        seen: set[str] = set()

        for fmt in reversed(raw_formats):
            direct_url = fmt.get("url")
            if not direct_url or not str(direct_url).startswith(("http://", "https://")):
                continue
            vcodec = fmt.get("vcodec") or "none"
            acodec = fmt.get("acodec") or "none"
            ext = (fmt.get("ext") or "mp4").lower()
            height = fmt.get("height")
            abr = fmt.get("abr")

            if vcodec != "none":
                kind = "video"
                quality = f"{height}p" if height else (fmt.get("format_note") or "HD")
                label = f"{quality} {ext.upper()}" + ("" if acodec != "none" else " (Video Only)")
                has_audio = acodec != "none"
            elif acodec != "none":
                kind = "audio"
                quality = f"{int(abr)} kbps" if abr else "Original"
                label = f"Audio {quality} ({ext.upper()})"
                has_audio = True
            else:
                continue

            dedupe_key = f"{kind}:{quality}:{ext}:{has_audio}"
            if dedupe_key in seen:
                continue
            seen.add(dedupe_key)

            formats.append(
                MediaFormat(
                    format_id=str(fmt.get("format_id") or len(formats) + 1),
                    label=label,
                    kind=kind,
                    container=ext,
                    quality=quality,
                    size_label=_format_bytes(fmt.get("filesize") or fmt.get("filesize_approx")),
                    url=direct_url,
                    has_audio=has_audio,
                )
            )
            if len(formats) >= 8:
                break

        return ExtractionResult(
            platform_id=spec.id,
            platform_name=spec.name,
            f2_app=spec.f2_app,
            source_url=url,
            title=str(info.get("title") or f"{spec.name} Media"),
            author=str(info.get("uploader") or info.get("channel") or "Unknown Creator"),
            duration_label=_format_duration(info.get("duration")),
            thumbnail_url=info.get("thumbnail"),
            engine_mode="F2 + yt-dlp live extractor",
            formats=formats,
        )

    async def _extract_with_crawler(self, url: str, spec: PlatformSpec) -> ExtractionResult:
        title: str | None = None
        author: str | None = None
        thumbnail: str | None = None
        video_url: str | None = None
        final_url = url

        async with BaseCrawler() as crawler:
            if spec.oembed_url:
                try:
                    oembed_endpoint = spec.oembed_url.format(url=quote_plus(url))
                    payload = await crawler.fetch_json(oembed_endpoint)
                    title = payload.get("title") or title
                    author = payload.get("author_name") or author
                    thumbnail = payload.get("thumbnail_url") or thumbnail
                except CrawlerError:
                    pass

            try:
                final_url, page_html = await crawler.fetch_text(url)
                title = title or _extract_meta(page_html, "og:title") or _extract_title(page_html)
                author = (
                    author
                    or _extract_meta(page_html, "author")
                    or _extract_meta(page_html, "twitter:creator")
                )
                thumbnail = (
                    thumbnail
                    or _extract_meta(page_html, "og:image")
                    or _extract_meta(page_html, "twitter:image")
                )
                video_url = (
                    _extract_meta(page_html, "og:video:secure_url")
                    or _extract_meta(page_html, "og:video")
                )
            except CrawlerError as exc:
                if not title:
                    raise CrawlerError(
                        f"Could not reach {spec.name} for this URL. "
                        "Verify the post is public and accessible, then try again."
                    ) from exc

        formats: list[MediaFormat] = []
        if video_url and video_url.startswith(("http://", "https://")):
            formats.append(
                MediaFormat(
                    format_id="og-video-hd",
                    label="MP4 Direct Stream",
                    kind="video",
                    container="mp4",
                    quality="Original",
                    size_label="Stream",
                    url=video_url,
                    has_audio=True,
                )
            )
        if thumbnail and thumbnail.startswith(("http://", "https://")):
            formats.append(
                MediaFormat(
                    format_id="cover-image",
                    label="Cover Image (JPG)",
                    kind="image",
                    container="jpg",
                    quality="Original",
                    size_label="Image",
                    url=thumbnail,
                    has_audio=False,
                )
            )

        notice: str | None = None
        if not video_url:
            notice = (
                f"Metadata extracted via F2 BaseCrawler ({spec.f2_app}). "
                "Install optional yt-dlp or f2 runtime in this environment to unlock full adaptive video and audio streams for this platform."
            )

        return ExtractionResult(
            platform_id=spec.id,
            platform_name=spec.name,
            f2_app=spec.f2_app,
            source_url=final_url,
            title=title or f"{spec.name} Media",
            author=author or f"{spec.name} Creator",
            duration_label="Unknown",
            thumbnail_url=thumbnail,
            engine_mode="F2 BaseCrawler metadata resolver",
            formats=formats,
            notice=notice,
        )
