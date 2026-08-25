"""Settings management service."""

from typing import Optional
from all_downloader.database.repository import Repository
from all_downloader.core.models import AppSettingsModel
from all_downloader.utils.paths import get_default_download_dir, get_temp_dir


class SettingsService:
    """Service to load, save, and access application configuration."""

    def __init__(self, repository: Optional[Repository] = None):
        self.repo = repository or Repository()
        self._settings: Optional[AppSettingsModel] = None

    def get_settings(self) -> AppSettingsModel:
        """Get current settings model or load from database."""
        if self._settings is None:
            self._settings = self.repo.load_settings()
            # Ensure defaults
            if not self._settings.default_download_dir:
                self._settings.default_download_dir = str(get_default_download_dir())
            if not self._settings.temp_dir:
                self._settings.temp_dir = str(get_temp_dir())
        return self._settings

    def save_settings(self, settings: AppSettingsModel) -> None:
        """Save settings model to database."""
        self._settings = settings
        self.repo.save_settings(settings)
