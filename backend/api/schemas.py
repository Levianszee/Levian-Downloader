"""Pydantic schemas for Levian Downloader REST API."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ExtractRequest(BaseModel):
    url: str = Field(
        ...,
        min_length=4,
        description="Public social media post or video URL to analyze.",
        examples=["https://www.youtube.com/watch?v=dQw4w9WgXcQ"],
    )


class MediaFormatResponse(BaseModel):
    format_id: str
    label: str
    kind: str
    container: str
    quality: str
    size_label: str
    url: str
    has_audio: bool


class ExtractResponse(BaseModel):
    platform_id: str
    platform_name: str
    f2_app: str
    source_url: str
    title: str
    author: str
    duration_label: str
    thumbnail_url: str | None = None
    engine_mode: str
    engine_used: str
    fallback_used: bool
    formats: list[MediaFormatResponse]
    notice: str | None = None


class PlatformItem(BaseModel):
    id: str
    name: str
    domains: list[str]
    media_types: list[str]
    f2_app: str
    primary_endpoint: str | None = None
    notes: str


class AppInfoResponse(BaseModel):
    product_name: str
    short_name: str
    tagline: str
    category: str
    description: str
    version: str
    architecture: str
    engines: dict[str, bool]


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    architecture: str
