"""F2 Core Architecture for Levian Downloader.

Preserves the modular F2 structure:
- conf: platform defaults, headers, and rate-limit configuration
- crawlers: BaseCrawler async HTTP client with retry support
- dl: BaseDownloader streaming and filename utilities
- apps: per-platform handlers and URL registry
"""
