"""Extraction orchestrator: Primary universalDownloader with automatic F2 backup."""

from __future__ import annotations

from dataclasses import dataclass

from backend.f2_core.apps.handlers import ExtractionResult, F2ExtractionHandler
from backend.f2_core.apps.registry import detect_platform, normalize_url
from backend.f2_core.crawlers.base_crawler import CrawlerError
from backend.services.universal_client import PrimaryEngineError, UniversalDownloaderClient


@dataclass
class OrchestratedExtraction:
    result: ExtractionResult
    engine_used: str  # "primary_universal" | "backup_f2"
    fallback_used: bool


class LevianOrchestrator:
    """Routes every extraction to universalDownloader first, then falls back to F2."""

    def __init__(self) -> None:
        self.primary = UniversalDownloaderClient()
        self.backup_f2 = F2ExtractionHandler()

    async def engine_status(self) -> dict[str, bool]:
        primary_online = await self.primary.is_healthy()
        return {
            "primary_universal_downloader": primary_online,
            "backup_f2_core": True,
            "f2_package": self.backup_f2.has_f2,
            "yt_dlp": self.backup_f2.has_ytdlp,
        }

    async def extract(self, raw_url: str) -> OrchestratedExtraction:
        url = normalize_url(raw_url)
        spec = detect_platform(url)

        primary_failure: str | None = None
        if spec.primary_endpoint:
            try:
                result = await self.primary.extract(url, spec)
                return OrchestratedExtraction(
                    result=result,
                    engine_used="primary_universal",
                    fallback_used=False,
                )
            except PrimaryEngineError as exc:
                primary_failure = str(exc)

        # Automatic fallback to F2 Backup Engine (or direct F2 for Weibo/Bilibili)
        try:
            f2_result = await self.backup_f2.extract(url)
        except CrawlerError as exc:
            if primary_failure:
                raise CrawlerError(
                    f"Primary engine failed ({primary_failure}) and F2 backup could not resolve {spec.name}: {exc}"
                ) from exc
            raise

        if primary_failure:
            f2_result.engine_mode = "Backup Engine (F2 Core Fallback)"
            fallback_note = (
                f"Primary engine fell back to F2 Backup ({spec.f2_app}) for this request."
            )
            f2_result.notice = (
                f"{fallback_note} {f2_result.notice}" if f2_result.notice else fallback_note
            )
            return OrchestratedExtraction(
                result=f2_result,
                engine_used="backup_f2",
                fallback_used=True,
            )

        f2_result.engine_mode = f"F2 Core Engine ({spec.f2_app})"
        return OrchestratedExtraction(
            result=f2_result,
            engine_used="backup_f2",
            fallback_used=False,
        )
