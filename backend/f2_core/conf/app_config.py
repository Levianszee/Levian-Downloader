"""Platform configuration definitions for Levian Downloader (Primary universalDownloader + Backup F2)."""

from __future__ import annotations

from dataclasses import dataclass


DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)


@dataclass(frozen=True)
class PlatformSpec:
    id: str
    name: str
    domains: tuple[str, ...]
    media_types: tuple[str, ...]
    f2_app: str
    primary_endpoint: str | None = None
    oembed_url: str | None = None
    notes: str = ""


PLATFORMS: tuple[PlatformSpec, ...] = (
    PlatformSpec(
        id="tiktok",
        name="TikTok",
        domains=("tiktok.com", "vm.tiktok.com", "vt.tiktok.com"),
        media_types=("Video", "Audio", "Photo Carousel"),
        f2_app="f2.apps.tiktok",
        primary_endpoint="/api/tiktok/download",
        oembed_url="https://www.tiktok.com/oembed?url={url}",
        notes="Watermark-free video, audio, and photo slides.",
    ),
    PlatformSpec(
        id="youtube",
        name="YouTube",
        domains=("youtube.com", "youtu.be", "music.youtube.com"),
        media_types=("Video", "Audio", "Shorts"),
        f2_app="f2.apps.youtube",
        primary_endpoint="/api/youtube/download",
        oembed_url="https://www.youtube.com/oembed?url={url}&format=json",
        notes="Standard videos, Shorts, and audio streams.",
    ),
    PlatformSpec(
        id="instagram",
        name="Instagram",
        domains=("instagram.com", "instagr.am"),
        media_types=("Reels", "Video", "Photo Carousel"),
        f2_app="f2.apps.instagram",
        primary_endpoint="/api/meta/download",
        oembed_url=None,
        notes="Public Reels, posts, and multi-slide carousels.",
    ),
    PlatformSpec(
        id="facebook",
        name="Facebook",
        domains=("facebook.com", "fb.watch", "m.facebook.com"),
        media_types=("Video", "Reels"),
        f2_app="f2.apps.facebook",
        primary_endpoint="/api/meta/download",
        oembed_url=None,
        notes="Public Watch videos and Reels.",
    ),
    PlatformSpec(
        id="twitter",
        name="X (Twitter)",
        domains=("x.com", "twitter.com", "t.co"),
        media_types=("Video", "GIF", "Photo"),
        f2_app="f2.apps.twitter",
        primary_endpoint="/api/twitter/download",
        oembed_url="https://publish.twitter.com/oembed?url={url}",
        notes="Public video posts, GIF attachments, and images.",
    ),
    PlatformSpec(
        id="threads",
        name="Threads",
        domains=("threads.net", "threads.com"),
        media_types=("Video", "Photo"),
        f2_app="f2.apps.threads",
        primary_endpoint="/api/threads/download",
        oembed_url=None,
        notes="Public Threads videos and image posts.",
    ),
    PlatformSpec(
        id="reddit",
        name="Reddit",
        domains=("reddit.com", "redd.it", "v.redd.it"),
        media_types=("Video", "GIF", "Photo"),
        f2_app="f2.apps.reddit",
        primary_endpoint="/api/reddit/download",
        oembed_url="https://www.reddit.com/oembed?url={url}",
        notes="Reddit video posts and hosted media.",
    ),
    PlatformSpec(
        id="pinterest",
        name="Pinterest",
        domains=("pinterest.com", "pin.it"),
        media_types=("Video", "Photo"),
        f2_app="f2.apps.pinterest",
        primary_endpoint="/api/pinterest/download",
        oembed_url=None,
        notes="Video pins and high-resolution image pins.",
    ),
    PlatformSpec(
        id="spotify",
        name="Spotify",
        domains=("open.spotify.com", "spotify.com"),
        media_types=("Audio", "Track"),
        f2_app="f2.apps.spotify",
        primary_endpoint="/api/spotify/download",
        oembed_url="https://open.spotify.com/oembed?url={url}",
        notes="Track metadata and audio downloads.",
    ),
    PlatformSpec(
        id="soundcloud",
        name="SoundCloud",
        domains=("soundcloud.com", "on.soundcloud.com"),
        media_types=("Audio",),
        f2_app="f2.apps.soundcloud",
        primary_endpoint="/api/soundcloud/download",
        oembed_url="https://soundcloud.com/oembed?format=json&url={url}",
        notes="Public SoundCloud audio tracks.",
    ),
    PlatformSpec(
        id="linkedin",
        name="LinkedIn",
        domains=("linkedin.com", "lnkd.in"),
        media_types=("Video", "Photo"),
        f2_app="f2.apps.linkedin",
        primary_endpoint="/api/linkedin/download",
        oembed_url=None,
        notes="Public LinkedIn video and media posts.",
    ),
    PlatformSpec(
        id="bluesky",
        name="Bluesky",
        domains=("bsky.app",),
        media_types=("Video", "Photo"),
        f2_app="f2.apps.bluesky",
        primary_endpoint="/api/bluesky/download",
        oembed_url=None,
        notes="Public Bluesky media posts.",
    ),
    PlatformSpec(
        id="capcut",
        name="CapCut",
        domains=("capcut.com",),
        media_types=("Video", "Template"),
        f2_app="f2.apps.capcut",
        primary_endpoint="/api/capcut/download",
        oembed_url=None,
        notes="CapCut template previews and video exports.",
    ),
    PlatformSpec(
        id="dailymotion",
        name="Dailymotion",
        domains=("dailymotion.com", "dai.ly"),
        media_types=("Video",),
        f2_app="f2.apps.dailymotion",
        primary_endpoint="/api/dailymotion/download",
        oembed_url="https://www.dailymotion.com/services/oembed?url={url}",
        notes="Dailymotion video streams.",
    ),
    PlatformSpec(
        id="kuaishou",
        name="Kuaishou",
        domains=("kuaishou.com", "v.kuaishou.com"),
        media_types=("Video",),
        f2_app="f2.apps.kuaishou",
        primary_endpoint="/api/kuaishou/download",
        oembed_url=None,
        notes="Kuaishou short videos.",
    ),
    PlatformSpec(
        id="snapchat",
        name="Snapchat",
        domains=("snapchat.com", "t.snapchat.com"),
        media_types=("Video", "Spotlight"),
        f2_app="f2.apps.snapchat",
        primary_endpoint="/api/snapchat/download",
        oembed_url=None,
        notes="Public Snapchat Spotlight clips.",
    ),
    PlatformSpec(
        id="tumblr",
        name="Tumblr",
        domains=("tumblr.com",),
        media_types=("Video", "GIF", "Photo"),
        f2_app="f2.apps.tumblr",
        primary_endpoint="/api/tumblr/download",
        oembed_url=None,
        notes="Tumblr media posts.",
    ),
    PlatformSpec(
        id="terabox",
        name="Terabox",
        domains=("terabox.com", "teraboxapp.com", "1024terabox.com"),
        media_types=("Video", "File"),
        f2_app="f2.apps.terabox",
        primary_endpoint="/api/terabox/download",
        oembed_url=None,
        notes="Shared Terabox links via primary engine.",
    ),
    PlatformSpec(
        id="weibo",
        name="Weibo",
        domains=("weibo.com", "m.weibo.cn", "weibo.cn"),
        media_types=("Video", "Photo"),
        f2_app="f2.apps.weibo",
        primary_endpoint=None,
        oembed_url=None,
        notes="Weibo video posts and multi-image feeds via F2 engine.",
    ),
    PlatformSpec(
        id="bilibili",
        name="Bilibili",
        domains=("bilibili.com", "b23.tv"),
        media_types=("Video", "Audio"),
        f2_app="f2.apps.bilibili",
        primary_endpoint=None,
        oembed_url=None,
        notes="BV/AV video metadata and separated audio tracks via F2 engine.",
    ),
)

PLATFORM_BY_ID: dict[str, PlatformSpec] = {spec.id: spec for spec in PLATFORMS}
