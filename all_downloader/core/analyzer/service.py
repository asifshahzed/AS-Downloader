"""URL Analyzer service for media extraction backend integration."""

import yt_dlp
from typing import Optional, Dict, Any, cast
from loguru import logger
from all_downloader.core.models import MediaInfo
from all_downloader.platforms.registry import PlatformRegistry
from all_downloader.utils.validators import is_valid_url


class AnalyzerService:
    """Service to validate and extract structured media metadata from URLs."""

    def __init__(self, registry: Optional[PlatformRegistry] = None):
        self.registry = registry or PlatformRegistry()

    def analyze(self, url: str) -> MediaInfo:
        """Validate URL and extract media metadata using yt-dlp backend and platform adapters."""
        url = url.strip()
        if not is_valid_url(url):
            raise ValueError(f"Invalid URL provided: {url}")

        logger.info(f"Analyzing URL: {url}")

        base_opts: Dict[str, Any] = {
            "extract_flat": False,
            "skip_download": True,
            "quiet": True,
            "no_warnings": True,
            "simulate": True,
            "ignoreerrors": False,
            "http_headers": {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
                "Accept-Language": "en-US,en;q=0.9",
            },
        }

        raw_data = None
        last_error = None

        # Strategy 1: Standard player client analysis
        try:
            with yt_dlp.YoutubeDL(cast(Any, base_opts)) as ydl:
                raw_data = ydl.extract_info(url, download=False)
        except Exception as e:
            last_error = e

        # Strategy 2: Browser cookies auto-detection fallback (Chrome, Edge, Firefox, Brave)
        if not raw_data:
            primary_error = last_error
            for browser in ["chrome", "edge", "firefox", "brave"]:
                try:
                    retry_opts = dict(base_opts)
                    retry_opts["cookiesfrombrowser"] = (browser,)
                    with yt_dlp.YoutubeDL(cast(Any, retry_opts)) as ydl:
                        raw_data = ydl.extract_info(url, download=False)
                        if raw_data:
                            logger.info(f"Analysis succeeded using {browser} browser cookies.")
                            break
                except Exception as b_err:
                    err_str = str(b_err)
                    if "could not find" in err_str and "cookies database" in err_str:
                        logger.debug(f"Cookie DB for {browser} not found: {err_str}")
                    else:
                        last_error = b_err

            if not raw_data and primary_error:
                last_error = primary_error

        if not raw_data:
            err_msg = str(last_error or "Unknown extraction error")
            logger.error(f"Analysis failed for URL {url}: {err_msg}")
            if "Sign in to confirm" in err_msg:
                raise RuntimeError(
                    "YouTube requested bot verification. Please log into YouTube in your browser (Chrome/Edge/Firefox) or retry."
                )
            raise RuntimeError(f"Could not analyze media URL: {err_msg}")

        # If playlist/multi-entry, take first entry for single media analysis or full info
        if "entries" in raw_data and raw_data["entries"]:
            entries = list(cast(Any, raw_data["entries"]))
            if entries and entries[0]:
                raw_data = entries[0]

        adapter = self.registry.get_adapter_for_url(url)
        media_info = adapter.extract_info(cast(Dict[str, Any], raw_data), url)
        logger.info(
            f"Analysis successful for '{media_info.title}' ({media_info.platform}). Formats found: {len(media_info.formats)}"
        )
        return media_info
