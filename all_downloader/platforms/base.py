"""Abstract PlatformAdapter base class."""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
from all_downloader.core.models import MediaInfo, FormatInfo, SubtitleInfo, FormatType


class PlatformAdapter(ABC):
    """Abstract interface for platform-specific media extraction adapters."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Name of the platform adapter."""
        pass

    @abstractmethod
    def can_handle(self, url: str) -> bool:
        """Check if this adapter can handle the given URL."""
        pass

    @abstractmethod
    def extract_info(self, raw_data: Dict[str, Any], url: str) -> MediaInfo:
        """Parse raw backend extraction dict into a structured MediaInfo instance."""
        pass
