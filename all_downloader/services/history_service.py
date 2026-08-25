"""Download history management service."""

from typing import List, Dict, Any, Optional
from all_downloader.database.repository import Repository


class HistoryService:
    """Service to add, view, search, and clear download history records."""

    def __init__(self, repository: Optional[Repository] = None):
        self.repo = repository or Repository()

    def add_entry(
        self,
        url: str,
        platform: str,
        title: str,
        creator: str,
        quality: str,
        format_name: str,
        file_path: str,
        file_size: int,
        duration: int = 0,
        status: str = "COMPLETED",
        media_id: Optional[str] = None,
    ) -> None:
        self.repo.add_history(
            url=url,
            platform=platform,
            title=title,
            creator=creator,
            quality=quality,
            format_name=format_name,
            file_path=file_path,
            file_size=file_size,
            duration=duration,
            status=status,
            media_id=media_id,
        )

    def get_history(self, search: Optional[str] = None, limit: int = 500) -> List[Dict[str, Any]]:
        return self.repo.get_history(search=search, limit=limit)

    def clear_all(self) -> None:
        self.repo.clear_history()

    def delete_item(self, history_id: int) -> None:
        self.repo.delete_history_item(history_id)
