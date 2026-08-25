"""Database repository for data access and persistence."""

import json
from datetime import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from all_downloader.database.db import get_session_factory
from all_downloader.database.models import (
    DownloadDB,
    HistoryDB,
    FavoriteDB,
    PresetDB,
    SettingDB,
    ScheduledJobDB,
    StatisticsDB,
)
from all_downloader.core.models import (
    DownloadJobItem,
    DownloadStatus,
    DownloadOptions,
    Preset,
    AppSettingsModel,
)


class Repository:
    """Repository handling all database persistence logic."""

    def __init__(self, session_factory=None):
        self.session_factory = session_factory or get_session_factory()

    def _get_session(self) -> Session:
        return self.session_factory()

    # --- DOWNLOAD JOBS / QUEUE ---

    def save_download_job(self, job: DownloadJobItem) -> None:
        with self._get_session() as session:
            db_item = session.query(DownloadDB).filter(DownloadDB.id == job.id).first()
            if not db_item:
                db_item = DownloadDB(id=job.id)
                session.add(db_item)

            db_item.url = job.url
            db_item.platform = job.platform
            db_item.title = job.title
            db_item.creator = job.creator
            db_item.status = job.status.value
            db_item.progress_percent = job.progress_percent
            db_item.speed_bytes_sec = job.speed_bytes_sec
            db_item.downloaded_bytes = job.downloaded_bytes
            db_item.total_bytes = job.total_bytes
            db_item.destination_path = job.destination_path
            db_item.error_message = job.error_message
            db_item.options_json = job.options.model_dump()
            db_item.created_at = job.created_at
            db_item.completed_at = job.completed_at
            session.commit()

    def get_download_job(self, job_id: str) -> Optional[DownloadJobItem]:
        with self._get_session() as session:
            db_item = session.query(DownloadDB).filter(DownloadDB.id == job_id).first()
            if not db_item:
                return None
            return self._db_to_job(db_item)

    def get_all_unfinished_jobs(self) -> List[DownloadJobItem]:
        with self._get_session() as session:
            unfinished_statuses = [
                DownloadStatus.WAITING.value,
                DownloadStatus.ANALYZING.value,
                DownloadStatus.DOWNLOADING.value,
                DownloadStatus.PROCESSING.value,
                DownloadStatus.MERGING.value,
                DownloadStatus.CONVERTING.value,
                DownloadStatus.PAUSED.value,
            ]
            items = session.query(DownloadDB).filter(DownloadDB.status.in_(unfinished_statuses)).all()
            return [self._db_to_job(item) for item in items]

    def delete_download_job(self, job_id: str) -> None:
        with self._get_session() as session:
            session.query(DownloadDB).filter(DownloadDB.id == job_id).delete()
            session.commit()

    def _db_to_job(self, db_item: DownloadDB) -> DownloadJobItem:
        opts_dict = db_item.options_json or {}
        options = DownloadOptions(**opts_dict)
        return DownloadJobItem(
            id=db_item.id,
            url=db_item.url,
            platform=db_item.platform,
            title=db_item.title,
            creator=db_item.creator,
            status=DownloadStatus(db_item.status),
            progress_percent=db_item.progress_percent,
            speed_bytes_sec=db_item.speed_bytes_sec,
            downloaded_bytes=db_item.downloaded_bytes,
            total_bytes=db_item.total_bytes,
            destination_path=db_item.destination_path,
            error_message=db_item.error_message,
            options=options,
            created_at=db_item.created_at or datetime.now(),
            completed_at=db_item.completed_at,
        )

    # --- HISTORY ---

    def add_history(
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
        with self._get_session() as session:
            item = HistoryDB(
                media_id=media_id,
                url=url,
                platform=platform,
                title=title,
                creator=creator,
                quality=quality,
                format=format_name,
                file_path=file_path,
                file_size=file_size,
                duration=duration,
                status=status,
                downloaded_at=datetime.now(),
            )
            session.add(item)
            session.commit()

    def get_history(self, search: Optional[str] = None, limit: int = 500) -> List[Dict[str, Any]]:
        with self._get_session() as session:
            query = session.query(HistoryDB)
            if search:
                pattern = f"%{search}%"
                query = query.filter(
                    (HistoryDB.title.like(pattern))
                    | (HistoryDB.creator.like(pattern))
                    | (HistoryDB.platform.like(pattern))
                    | (HistoryDB.url.like(pattern))
                )
            items = query.order_by(HistoryDB.downloaded_at.desc()).limit(limit).all()
            return [
                {
                    "id": item.id,
                    "media_id": item.media_id,
                    "url": item.url,
                    "platform": item.platform,
                    "title": item.title,
                    "creator": item.creator,
                    "quality": item.quality,
                    "format": item.format,
                    "file_path": item.file_path,
                    "file_size": item.file_size,
                    "duration": item.duration,
                    "status": item.status,
                    "downloaded_at": item.downloaded_at,
                }
                for item in items
            ]

    def clear_history(self) -> None:
        with self._get_session() as session:
            session.query(HistoryDB).delete()
            session.commit()

    def delete_history_item(self, history_id: int) -> None:
        with self._get_session() as session:
            session.query(HistoryDB).filter(HistoryDB.id == history_id).delete()
            session.commit()

    # --- FAVORITES ---

    def add_favorite(self, title: str, url: str, platform: str, item_type: str = "URL") -> None:
        with self._get_session() as session:
            fav = FavoriteDB(title=title, url=url, platform=platform, item_type=item_type)
            session.add(fav)
            session.commit()

    def get_favorites(self) -> List[Dict[str, Any]]:
        with self._get_session() as session:
            items = session.query(FavoriteDB).order_by(FavoriteDB.added_at.desc()).all()
            return [
                {
                    "id": item.id,
                    "title": item.title,
                    "url": item.url,
                    "platform": item.platform,
                    "item_type": item.item_type,
                    "added_at": item.added_at,
                }
                for item in items
            ]

    def delete_favorite(self, fav_id: int) -> None:
        with self._get_session() as session:
            session.query(FavoriteDB).filter(FavoriteDB.id == fav_id).delete()
            session.commit()

    # --- PRESETS ---

    def save_preset(self, preset: Preset) -> None:
        with self._get_session() as session:
            db_item = None
            if preset.id:
                db_item = session.query(PresetDB).filter(PresetDB.id == preset.id).first()
            if not db_item:
                db_item = session.query(PresetDB).filter(PresetDB.name == preset.name).first()
            if not db_item:
                db_item = PresetDB(name=preset.name)
                session.add(db_item)

            db_item.description = preset.description
            db_item.quality = preset.quality
            db_item.format = preset.format
            db_item.download_type = preset.download_type.value
            db_item.audio_bitrate = preset.audio_bitrate
            db_item.download_thumbnail = preset.download_thumbnail
            db_item.embed_subtitles = preset.embed_subtitles
            session.commit()

    def get_presets(self) -> List[Preset]:
        with self._get_session() as session:
            items = session.query(PresetDB).all()
            if not items:
                # Seed default presets
                default_presets = [
                    Preset(name="YouTube HD", description="Best available video up to 1080p MP4", quality="1080p", format="mp4"),
                    Preset(name="High Quality Music", description="320kbps MP3 audio extraction", quality="best", format="mp3", download_type="audio", audio_bitrate="320k"),
                    Preset(name="Archive Quality", description="Best possible video stream with subtitles and metadata", quality="best", format="mkv", embed_subtitles=True),
                ]
                for p in default_presets:
                    self.save_preset(p)
                items = session.query(PresetDB).all()

            return [
                Preset(
                    id=item.id,
                    name=item.name,
                    description=item.description,
                    quality=item.quality,
                    format=item.format,
                    download_type=item.download_type,
                    audio_bitrate=item.audio_bitrate,
                    download_thumbnail=item.download_thumbnail,
                    embed_subtitles=item.embed_subtitles,
                )
                for item in items
            ]

    # --- SETTINGS ---

    def load_settings(self) -> AppSettingsModel:
        with self._get_session() as session:
            items = session.query(SettingDB).all()
            settings_dict = {item.key: json.loads(item.value) for item in items}
            return AppSettingsModel(**settings_dict)

    def save_settings(self, settings: AppSettingsModel) -> None:
        with self._get_session() as session:
            dumped = settings.model_dump()
            for key, val in dumped.items():
                val_json = json.dumps(val)
                db_item = session.query(SettingDB).filter(SettingDB.key == key).first()
                if not db_item:
                    db_item = SettingDB(key=key, value=val_json)
                    session.add(db_item)
                else:
                    db_item.value = val_json
            session.commit()

    # --- STATISTICS ---

    def record_statistic(
        self, platform: str, format_name: str, quality: str, bytes_downloaded: int, is_success: bool = True
    ) -> None:
        today_str = datetime.now().strftime("%Y-%m-%d")
        with self._get_session() as session:
            stat = StatisticsDB(
                download_date=today_str,
                platform=platform,
                format=format_name,
                quality=quality,
                bytes_downloaded=bytes_downloaded,
                is_success=is_success,
            )
            session.add(stat)
            session.commit()

    def get_statistics_summary(self) -> Dict[str, Any]:
        with self._get_session() as session:
            all_stats = session.query(StatisticsDB).all()
            total_downloads = len(all_stats)
            successful = sum(1 for s in all_stats if s.is_success)
            failed = total_downloads - successful
            total_bytes = sum(s.bytes_downloaded for s in all_stats if s.is_success)

            platform_counts: Dict[str, int] = {}
            format_counts: Dict[str, int] = {}

            for s in all_stats:
                platform_counts[s.platform] = platform_counts.get(s.platform, 0) + 1
                format_counts[s.format] = format_counts.get(s.format, 0) + 1

            return {
                "total_downloads": total_downloads,
                "successful": successful,
                "failed": failed,
                "total_bytes": total_bytes,
                "success_rate": (successful / total_downloads * 100.0) if total_downloads > 0 else 0.0,
                "by_platform": platform_counts,
                "by_format": format_counts,
            }
