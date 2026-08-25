"""Statistics aggregation service."""

from typing import Dict, Any, Optional
from all_downloader.database.repository import Repository


class StatisticsService:
    """Service to track download metrics and aggregate statistics for dashboard display."""

    def __init__(self, repository: Optional[Repository] = None):
        self.repo = repository or Repository()

    def record_download(
        self, platform: str, format_name: str, quality: str, bytes_downloaded: int, is_success: bool = True
    ) -> None:
        self.repo.record_statistic(
            platform=platform,
            format_name=format_name,
            quality=quality,
            bytes_downloaded=bytes_downloaded,
            is_success=is_success,
        )

    def get_summary(self) -> Dict[str, Any]:
        return self.repo.get_statistics_summary()
