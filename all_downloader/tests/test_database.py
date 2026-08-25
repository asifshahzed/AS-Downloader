"""Unit tests for SQLite database repository, settings, history, and statistics."""

import pytest
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from all_downloader.database.db import Base
from all_downloader.database.repository import Repository
from all_downloader.core.models import DownloadJobItem, DownloadOptions, DownloadStatus, AppSettingsModel


@pytest.fixture
def test_repo(tmp_path):
    db_file = tmp_path / "test.db"
    engine = create_engine(f"sqlite:///{db_file}")
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return Repository(session_factory=session_factory)


def test_save_and_get_download_job(test_repo):
    options = DownloadOptions(url="https://youtube.com/watch?v=123", destination_dir="/downloads")
    job = DownloadJobItem(
        id="job-1",
        url="https://youtube.com/watch?v=123",
        platform="YouTube",
        title="Test Video",
        creator="Test Creator",
        status=DownloadStatus.WAITING,
        options=options,
    )
    test_repo.save_download_job(job)

    loaded = test_repo.get_download_job("job-1")
    assert loaded is not None
    assert loaded.title == "Test Video"
    assert loaded.platform == "YouTube"
    assert loaded.status == DownloadStatus.WAITING


def test_history_and_statistics(test_repo):
    test_repo.add_history(
        url="https://youtube.com/watch?v=123",
        platform="YouTube",
        title="History Video",
        creator="Creator A",
        quality="1080p",
        format_name="mp4",
        file_path="/downloads/video.mp4",
        file_size=1048576,
    )

    history = test_repo.get_history()
    assert len(history) == 1
    assert history[0]["title"] == "History Video"

    test_repo.record_statistic("YouTube", "mp4", "1080p", 1048576, is_success=True)
    summary = test_repo.get_statistics_summary()
    assert summary["total_downloads"] == 1
    assert summary["successful"] == 1
    assert summary["total_bytes"] == 1048576


def test_settings_save_and_load(test_repo):
    settings = AppSettingsModel(
        theme="Light",
        default_quality="720p",
        max_concurrent_downloads=5,
    )
    test_repo.save_settings(settings)

    loaded = test_repo.load_settings()
    assert loaded.theme == "Light"
    assert loaded.default_quality == "720p"
    assert loaded.max_concurrent_downloads == 5
