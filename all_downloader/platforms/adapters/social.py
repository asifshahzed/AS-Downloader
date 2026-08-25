"""Social media platforms adapter (Instagram, TikTok, Twitter/X, Facebook, etc)."""

import re
from typing import Dict, Any
from all_downloader.platforms.adapters.generic import GenericAdapter
from all_downloader.core.models import MediaInfo
from all_downloader.utils.validators import detect_platform


class SocialPlatformAdapter(GenericAdapter):
    """Adapter for major social platforms."""

    @property
    def name(self) -> str:
        return "SocialMedia"

    def can_handle(self, url: str) -> bool:
        platform = detect_platform(url)
        return platform in [
            "Instagram", "TikTok", "Facebook", "Twitter/X",
            "Reddit", "Pinterest", "Vimeo", "Twitch", "SoundCloud"
        ]

    def extract_info(self, raw_data: Dict[str, Any], url: str) -> MediaInfo:
        info = super().extract_info(raw_data, url)
        info.platform = detect_platform(url)
        return info
