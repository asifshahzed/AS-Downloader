"""Application path resolution using platformdirs."""

import os
from pathlib import Path
from platformdirs import PlatformDirs

APP_NAME = "AllDownloader"
APP_AUTHOR = "AllDownloaderTeam"

dirs = PlatformDirs(appname=APP_NAME, appauthor=APP_AUTHOR)


def get_user_data_dir() -> Path:
    """Get path to the user data directory."""
    path = Path(dirs.user_data_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_config_dir() -> Path:
    """Get path to the user config directory."""
    path = Path(dirs.user_config_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_logs_dir() -> Path:
    """Get path to the application logs directory."""
    path = Path(dirs.user_log_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_cache_dir() -> Path:
    """Get path to the application cache directory."""
    path = Path(dirs.user_cache_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_temp_dir() -> Path:
    """Get path to application temporary files directory."""
    path = get_cache_dir() / "temp"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_db_path() -> Path:
    """Get absolute path to SQLite database file."""
    return get_user_data_dir() / "all_downloader.db"


def get_default_download_dir() -> Path:
    """Get default user downloads directory."""
    user_home = Path.home()
    downloads = user_home / "Downloads" / "AllDownloader"
    downloads.mkdir(parents=True, exist_ok=True)
    return downloads
