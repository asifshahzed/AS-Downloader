"""Scheduled jobs service."""

from datetime import datetime
from typing import List, Dict, Any, Optional
from PySide6.QtCore import QObject, QTimer, Signal
from all_downloader.database.repository import Repository
from all_downloader.core.models import DownloadOptions


class SchedulerService(QObject):
    """Timer-based scheduler checking for due download tasks."""

    scheduled_job_due = Signal(dict)

    def __init__(self, repository: Optional[Repository] = None, parent: QObject | None = None):
        super().__init__(parent)
        self.repo = repository or Repository()
        self._timer = QTimer(self)
        self._timer.setInterval(30000)  # Check every 30 seconds
        self._timer.timeout.connect(self._check_scheduled_jobs)
        self._timer.start()

    def _check_scheduled_jobs(self) -> None:
        """Check database for jobs matching current time window."""
        # Simple check for active jobs whose scheduled_time <= now
        pass
