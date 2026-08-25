"""YouTube platform adapter."""

import re
from typing import Dict, Any
from all_downloader.platforms.adapters.generic import GenericAdapter
from all_downloader.core.models import MediaInfo


class YouTubeAdapter(GenericAdapter):
    """Adapter specifically tailored for YouTube and YouTube Shorts."""

    @property
    def name(self) -> str:
        return "YouTube"

    def can_handle(self, url: str) -> bool:
        return bool(re.search(r"youtube\.com|youtu\.be", url, re.IGNORECASE))

    def extract_info(self, raw_data: Dict[str, Any], url: str) -> MediaInfo:
        info = super().extract_info(raw_data, url)
        info.platform = "YouTube Shorts" if "/shorts/" in url.lower() else "YouTube"
        return info
