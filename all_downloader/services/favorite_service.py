"""Favorites service for URLs, channels, playlists, and presets."""

from typing import List, Dict, Any, Optional
from all_downloader.database.repository import Repository


class FavoriteService:
    """Service to add, retrieve, and remove favorites."""

    def __init__(self, repository: Optional[Repository] = None):
        self.repo = repository or Repository()

    def add_favorite(self, title: str, url: str, platform: str, item_type: str = "URL") -> None:
        self.repo.add_favorite(title, url, platform, item_type)

    def get_favorites(self) -> List[Dict[str, Any]]:
        return self.repo.get_favorites()

    def remove_favorite(self, fav_id: int) -> None:
        self.repo.delete_favorite(fav_id)
