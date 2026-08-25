"""SQLAlchemy database table definitions."""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, JSON
from all_downloader.database.db import Base


class DownloadDB(Base):
    __tablename__ = "downloads"

    id = Column(String(64), primary_key=True)
    url = Column(Text, nullable=False)
    platform = Column(String(64), nullable=False)
    title = Column(Text, nullable=False)
    creator = Column(Text, default="Unknown Creator")
    status = Column(String(32), default="WAITING")
    progress_percent = Column(Float, default=0.0)
    speed_bytes_sec = Column(Float, default=0.0)
    downloaded_bytes = Column(Integer, default=0)
    total_bytes = Column(Integer, default=0)
    destination_path = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    options_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    completed_at = Column(DateTime, nullable=True)


class HistoryDB(Base):
    __tablename__ = "history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    media_id = Column(String(128), nullable=True)
    url = Column(Text, nullable=False)
    platform = Column(String(64), nullable=False)
    title = Column(Text, nullable=False)
    creator = Column(Text, default="Unknown Creator")
    quality = Column(String(32), nullable=True)
    format = Column(String(32), nullable=True)
    file_path = Column(Text, nullable=True)
    file_size = Column(Integer, default=0)
    duration = Column(Integer, default=0)
    status = Column(String(32), default="COMPLETED")
    downloaded_at = Column(DateTime, default=datetime.now)


class FavoriteDB(Base):
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(Text, nullable=False)
    url = Column(Text, nullable=False)
    platform = Column(String(64), nullable=False)
    item_type = Column(String(32), default="URL")  # URL, Creator, Channel, Playlist
    added_at = Column(DateTime, default=datetime.now)


class PresetDB(Base):
    __tablename__ = "presets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(128), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    quality = Column(String(32), default="best")
    format = Column(String(32), default="mp4")
    download_type = Column(String(32), default="video")
    audio_bitrate = Column(String(32), default="320k")
    download_thumbnail = Column(Boolean, default=True)
    embed_subtitles = Column(Boolean, default=False)


class SettingDB(Base):
    __tablename__ = "settings"

    key = Column(String(128), primary_key=True)
    value = Column(Text, nullable=False)


class ScheduledJobDB(Base):
    __tablename__ = "scheduled_jobs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    url = Column(Text, nullable=False)
    schedule_type = Column(String(32), default="ONCE")  # ONCE, DAILY, WEEKLY
    scheduled_time = Column(DateTime, nullable=False)
    options_json = Column(JSON, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)


class StatisticsDB(Base):
    __tablename__ = "statistics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    download_date = Column(String(10), nullable=False)  # YYYY-MM-DD
    platform = Column(String(64), nullable=False)
    format = Column(String(32), nullable=False)
    quality = Column(String(32), nullable=False)
    bytes_downloaded = Column(Integer, default=0)
    is_success = Column(Boolean, default=True)
