"""Preset configuration service."""

from typing import List, Optional
from all_downloader.database.repository import Repository
from all_downloader.core.models import Preset


class PresetService:
    """Service to load, create, and manage download presets."""

    def __init__(self, repository: Optional[Repository] = None):
        self.repo = repository or Repository()

    def get_presets(self) -> List[Preset]:
        return self.repo.get_presets()

    def save_preset(self, preset: Preset) -> None:
        self.repo.save_preset(preset)
