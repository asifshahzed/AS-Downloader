"""Unit tests for persistent Queue Manager."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from all_downloader.database.db import Base
from all_downloader.database.repository import Repository
from all_downloader.core.queue.manager import QueueManager
from all_downloader.core.models import DownloadOptions, DownloadStatus


@pytest.fixture
def queue_manager(tmp_path):
    db_file = tmp_path / "queue_test.db"
    engine = create_engine(f"sqlite:///{db_file}")
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    repo = Repository(session_factory=session_factory)
    qm = QueueManager(repository=repo, max_concurrent=2)
    qm._is_paused = True  # Pause queue to prevent worker execution during unit tests
    return qm


def test_queue_add_and_pause(queue_manager, tmp_path):
    opts = DownloadOptions(url="https://youtube.com/watch?v=999", destination_dir=str(tmp_path))
    job = queue_manager.add_job(opts, title="Queue Title", platform="YouTube")

    assert job.id in queue_manager._jobs
    assert queue_manager._jobs[job.id].title == "Queue Title"

    queue_manager.pause_job(job.id)
    assert queue_manager._jobs[job.id].status == DownloadStatus.PAUSED
