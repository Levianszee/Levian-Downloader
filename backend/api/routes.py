"""API endpoints for Levian Downloader."""

from __future__ import annotations

import httpx
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

from backend.api.schemas import (
    AppInfoResponse,
    ExtractRequest,
    ExtractResponse,
    MediaFormatResponse,
    PlatformItem,
)
from backend.config import settings
from backend.f2_core.apps.registry import UnsupportedPlatformError
from backend.f2_core.conf.app_config import PLATFORMS
from backend.f2_core.crawlers.base_crawler import CrawlerError
from backend.f2_core.dl.base_downloader import BaseDownloader, DownloadSecurityError
from backend.services.orchestrator import LevianOrchestrator

router = APIRouter(prefix="/api/v1", tags=["Levian Downloader API"])
orchestrator = LevianOrchestrator()
downloader = BaseDownloader()


@router.get("/info", response_model=AppInfoResponse, summary="Get Levian Downloader metadata")
async def get_app_info() -> AppInfoResponse:
    """Return official Levian Downloader metadata and live primary + backup engine status."""
    return AppInfoResponse(
        product_name=settings.app_name,
        short_name=settings.short_name,
        tagline=settings.tagline,
        category=settings.category,
        description=settings.description,
        version=settings.version,
        architecture=settings.architecture,
        engines=await orchestrator.engine_status(),
    )


@router.get("/platforms", response_model=list[PlatformItem], summary="List supported platforms")
async def list_platforms() -> list[PlatformItem]:
    """Return all social networks registered in Levian Downloader."""
    return [
        PlatformItem(
            id=spec.id,
            name=spec.name,
            domains=list(spec.domains),
            media_types=list(spec.media_types),
            f2_app=spec.f2_app,
            primary_endpoint=spec.primary_endpoint,
            notes=spec.notes,
        )
        for spec in PLATFORMS
    ]


@router.post("/extract", response_model=ExtractResponse, summary="Extract media metadata and streams")
async def extract_media(payload: ExtractRequest) -> ExtractResponse:
    """Extract via Primary universalDownloader engine with automatic F2 Backup fallback."""
    try:
        orchestrated = await orchestrator.extract(payload.url)
    except UnsupportedPlatformError as exc:
        raise HTTPException(
            status_code=422,
            detail={
                "code": "UNSUPPORTED_PLATFORM",
                "message": str(exc),
                "action": "Paste a public link from one of the supported platforms listed below.",
            },
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "INVALID_URL",
                "message": str(exc),
                "action": "Check that your link starts with https:// and points to a specific post.",
            },
        ) from exc
    except CrawlerError as exc:
        raise HTTPException(
            status_code=502,
            detail={
                "code": "UPSTREAM_UNREACHABLE",
                "message": str(exc),
                "action": "Confirm the post is public and not region-locked, then retry.",
            },
        ) from exc

    result = orchestrated.result
    return ExtractResponse(
        platform_id=result.platform_id,
        platform_name=result.platform_name,
        f2_app=result.f2_app,
        source_url=result.source_url,
        title=result.title,
        author=result.author,
        duration_label=result.duration_label,
        thumbnail_url=result.thumbnail_url,
        engine_mode=result.engine_mode,
        engine_used=orchestrated.engine_used,
        fallback_used=orchestrated.fallback_used,
        formats=[
            MediaFormatResponse(
                format_id=fmt.format_id,
                label=fmt.label,
                kind=fmt.kind,
                container=fmt.container,
                quality=fmt.quality,
                size_label=fmt.size_label,
                url=fmt.url,
                has_audio=fmt.has_audio,
            )
            for fmt in result.formats
        ],
        notice=result.notice,
    )


@router.get("/download", summary="Stream media file through Levian F2 downloader")
async def proxy_download(
    media_url: str = Query(..., description="Direct public media URL returned by /api/v1/extract"),
    filename: str = Query("levian_media", description="Preferred output filename"),
    ext: str = Query("mp4", description="File extension such as mp4, mp3, or jpg"),
) -> StreamingResponse:
    """Proxy and stream a validated media asset with a sanitized attachment filename."""
    safe_name = downloader.sanitize_filename(filename, ext)
    try:
        content_type, body = await downloader.stream_media(media_url)
    except DownloadSecurityError as exc:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "INVALID_MEDIA_TARGET",
                "message": str(exc),
                "action": "Use a direct media URL returned by Levian Downloader.",
            },
        ) from exc
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=502,
            detail={
                "code": "DOWNLOAD_STREAM_FAILED",
                "message": f"Upstream media server rejected the download: {exc}",
                "action": "Re-analyze the original link to refresh temporary media tokens.",
            },
        ) from exc

    return StreamingResponse(
        body,
        media_type=content_type,
        headers={
            "Content-Disposition": f'attachment; filename="{safe_name}"',
            "X-Powered-By": settings.app_name,
        },
    )
