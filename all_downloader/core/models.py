"""Core domain models for media info, formats, jobs, and settings."""

from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class DownloadStatus(str, Enum):
    WAITING = "WAITING"
    ANALYZING = "ANALYZING"
    DOWNLOADING = "DOWNLOADING"
    PROCESSING = "PROCESSING"
    MERGING = "MERGING"
    CONVERTING = "CONVERTING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
    PAUSED = "PAUSED"


class FormatType(str, Enum):
    VIDEO = "video"
    AUDIO = "audio"
    BOTH = "both"


class FormatInfo(BaseModel):
    format_id: str
    extension: str
    resolution: Optional[str] = None  # e.g., "1080p", "720p"
    width: Optional[int] = None
    height: Optional[int] = None
    note: Optional[str] = None
    vcodec: Optional[str] = None
    acodec: Optional[str] = None
    filesize: Optional[int] = None
    fps: Optional[float] = None
    tbr: Optional[float] = None  # total bitrate
    format_type: FormatType = FormatType.BOTH


class SubtitleInfo(BaseModel):
    language_code: str
    language_name: str
    url: Optional[str] = None
    ext: str = "vtt"
    is_auto_generated: bool = False


class MediaInfo(BaseModel):
    url: str
    platform: str = "Other"
    media_id: Optional[str] = None
    title: str = "Untitled Media"
    creator: Optional[str] = "Unknown Creator"
    duration: Optional[int] = None  # in seconds
    thumbnail_url: Optional[str] = None
    description: Optional[str] = None
    upload_date: Optional[str] = None
    view_count: Optional[int] = None
    like_count: Optional[int] = None
    tags: List[str] = Field(default_factory=list)
    formats: List[FormatInfo] = Field(default_factory=list)
    subtitles: List[SubtitleInfo] = Field(default_factory=list)
    raw_info: Dict = Field(default_factory=dict)


class DownloadOptions(BaseModel):
    url: str
    destination_dir: str
    quality: str = "best"  # e.g. "1080p", "720p", "best"
    format: str = "mp4"    # e.g. "mp4", "mkv", "mp3", "m4a", "wav"
    download_type: FormatType = FormatType.VIDEO
    format_id: Optional[str] = None
    audio_format: Optional[str] = None  # e.g. "mp3", "m4a", "flac"
    audio_bitrate: str = "320k"
    embed_subtitles: bool = False
    subtitle_langs: List[str] = Field(default_factory=list)
    download_thumbnail: bool = False
    custom_filename_template: Optional[str] = None
    speed_limit_kbps: Optional[int] = None


class DownloadJobItem(BaseModel):
    id: str
    url: str
    platform: str
    title: str
    creator: str
    status: DownloadStatus = DownloadStatus.WAITING
    progress_percent: float = 0.0
    speed_bytes_sec: float = 0.0
    downloaded_bytes: int = 0
    total_bytes: int = 0
    eta_seconds: Optional[int] = None
    destination_path: Optional[str] = None
    error_message: Optional[str] = None
    options: DownloadOptions
    created_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None


class Preset(BaseModel):
    id: Optional[int] = None
    name: str
    description: Optional[str] = None
    quality: str = "best"
    format: str = "mp4"
    download_type: FormatType = FormatType.VIDEO
    audio_bitrate: str = "320k"
    download_thumbnail: bool = True
    embed_subtitles: bool = False


class AppSettingsModel(BaseModel):
    theme: str = "Dark"  # "Dark", "Light", "System"
    language: str = "English"
    default_download_dir: str = ""
    always_ask_download_location: bool = True
    default_quality: str = "best"
    default_format: str = "mp4"
    max_concurrent_downloads: int = 3
    retry_count: int = 3
    retry_delay_seconds: int = 5
    speed_limit_kbps: int = 0  # 0 = unlimited
    filename_template: str = "{title}"
    folder_template: str = "{platform}"
    duplicate_behavior: str = "Rename"  # "Skip", "Replace", "Rename", "Ask"
    ffmpeg_path: str = ""
    temp_dir: str = ""
    clipboard_monitoring: bool = True
    notifications_enabled: bool = True
    log_level: str = "INFO"
    update_channel: str = "Stable"  # "Stable", "Beta"
    auto_check_updates: bool = True
    update_frequency: str = "Once per day"  # "Every Startup", "Once per day", "Once per week", "Never"
    last_update_check_iso: str = ""
    skipped_version: str = ""
    github_owner: str = "asifshahzed"
    github_repo: str = "AS-Downloader"
    last_installed_version_notified: str = ""
