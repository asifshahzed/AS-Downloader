"""Platform adapter registry."""

from typing import List, Optional
from all_downloader.platforms.base import PlatformAdapter
from all_downloader.platforms.adapters.youtube import YouTubeAdapter
from all_downloader.platforms.adapters.social import SocialPlatformAdapter
from all_downloader.platforms.adapters.generic import GenericAdapter


class PlatformRegistry:
    """Registry managing available platform adapters."""

    def __init__(self):
        self._adapters: List[PlatformAdapter] = [
            YouTubeAdapter(),
            SocialPlatformAdapter(),
            GenericAdapter(),  # Always last fallback
        ]

    def register_adapter(self, adapter: PlatformAdapter) -> None:
        """Register a new platform adapter with high priority."""
        self._adapters.insert(0, adapter)

    def get_adapter_for_url(self, url: str) -> PlatformAdapter:
        """Find the matching adapter for a URL."""
        for adapter in self._adapters:
            if adapter.can_handle(url):
                return adapter
        return self._adapters[-1]  # Generic fallback
