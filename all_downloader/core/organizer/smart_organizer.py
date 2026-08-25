"""Smart file and directory template organizer."""

from datetime import datetime
from pathlib import Path
from typing import Optional
from all_downloader.utils.filenames import sanitize_filename, ensure_within_directory
from all_downloader.core.models import MediaInfo, DownloadOptions


class SmartOrganizer:
    """Utility to build organized directory and file paths using template strings."""

    @staticmethod
    def resolve_destination(
        base_dir: str,
        folder_template: str,
        filename_template: str,
        media: MediaInfo,
        options: DownloadOptions,
    ) -> Path:
        base_path = Path(base_dir).resolve()
        
        now = datetime.now()
        date_str = media.upload_date or now.strftime("%Y-%m-%d")
        creator_clean = sanitize_filename(media.creator or "Unknown Creator")
        platform_clean = sanitize_filename(media.platform or "Other")
        title_clean = sanitize_filename(media.title or "Untitled Media")
        media_id_clean = sanitize_filename(media.media_id or "id")
        quality_clean = sanitize_filename(options.quality or "best")

        # Evaluate folder template
        folder_subpath = folder_template.format(
            creator=creator_clean,
            platform=platform_clean,
            date=date_str,
            title=title_clean,
            id=media_id_clean,
            quality=quality_clean,
        ) if folder_template else platform_clean

        dest_dir = base_path / folder_subpath
        dest_dir.mkdir(parents=True, exist_ok=True)

        if not ensure_within_directory(dest_dir, base_path):
            dest_dir = base_path

        return dest_dir
