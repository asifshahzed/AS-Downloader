"""Persistent Queue Manager coordinating concurrent background download workers."""

import uuid
from typing import Dict, List, Optional
from PySide6.QtCore import QObject, Signal
from loguru import logger

from all_downloader.core.models import DownloadJobItem, DownloadStatus, DownloadOptions
from all_downloader.database.repository import Repository
from all_downloader.services.history_service import HistoryService
from all_downloader.services.statistics_service import StatisticsService
from all_downloader.workers.download_worker import DownloadWorker


class QueueManager(QObject):
    """Manages persistent download queue, active worker thread pools, retries, and signals."""

    job_added = Signal(DownloadJobItem)
    job_updated = Signal(DownloadJobItem)
    job_completed = Signal(DownloadJobItem)
    job_failed = Signal(DownloadJobItem, str)
    queue_status_changed = Signal(bool)  # is_running

    def __init__(
        self,
        repository: Optional[Repository] = None,
        history_service: Optional[HistoryService] = None,
        statistics_service: Optional[StatisticsService] = None,
        max_concurrent: int = 3,
        parent=None,
    ):
        super().__init__(parent)
        self.repo = repository or Repository()
        self.history_service = history_service or HistoryService(self.repo)
        self.stats_service = statistics_service or StatisticsService(self.repo)
        self.max_concurrent = max_concurrent

        self._jobs: Dict[str, DownloadJobItem] = {}
        self._workers: Dict[str, DownloadWorker] = {}
        self._retry_counts: Dict[str, int] = {}
        self._is_paused = False

    def load_persisted_queue(self) -> List[DownloadJobItem]:
        """Load unfinished jobs from database upon application startup."""
        unfinished = self.repo.get_all_unfinished_jobs()
        for job in unfinished:
            self._jobs[job.id] = job
        return unfinished

    def add_job(self, options: DownloadOptions, title: str = "Media", platform: str = "Other", creator: str = "Unknown") -> DownloadJobItem:
        """Create and queue a new download job."""
        job_id = str(uuid.uuid4())
        job = DownloadJobItem(
            id=job_id,
            url=options.url,
            platform=platform,
            title=title,
            creator=creator,
            status=DownloadStatus.WAITING,
            options=options,
        )
        self._jobs[job_id] = job
        self.repo.save_download_job(job)
        self.job_added.emit(job)
        logger.info(f"Queued download job: {job_id} ({title})")

        self.process_queue()
        return job

    def process_queue(self) -> None:
        """Schedule waiting jobs up to max_concurrent limit."""
        if self._is_paused:
            return

        active_count = len(self._workers)
        if active_count >= self.max_concurrent:
            return

        waiting_jobs = [j for j in self._jobs.values() if j.status == DownloadStatus.WAITING]
        for job in waiting_jobs:
            if len(self._workers) >= self.max_concurrent:
                break
            self._start_job(job)

    def _start_job(self, job: DownloadJobItem) -> None:
        job.status = DownloadStatus.DOWNLOADING
        self.repo.save_download_job(job)
        self.job_updated.emit(job)

        worker = DownloadWorker(job=job)
        worker.progress_updated.connect(self._on_worker_progress)
        worker.download_completed.connect(self._on_worker_completed)
        worker.download_failed.connect(self._on_worker_failed)

        self._workers[job.id] = worker
        worker.start()
        logger.info(f"Started worker for job {job.id}")

    def _on_worker_progress(self, data: dict) -> None:
        job_id = data.get("job_id")
        if not job_id or job_id not in self._jobs:
            return
        job = self._jobs[job_id]
        job.progress_percent = data.get("progress_percent", job.progress_percent)
        job.speed_bytes_sec = data.get("speed_bytes_sec", job.speed_bytes_sec)
        job.downloaded_bytes = data.get("downloaded_bytes", job.downloaded_bytes)
        job.total_bytes = data.get("total_bytes", job.total_bytes)
        job.eta_seconds = data.get("eta_seconds")
        
        self.job_updated.emit(job)

    def _on_worker_completed(self, job_id: str, dest_path: str) -> None:
        if job_id in self._workers:
            del self._workers[job_id]

        if job_id in self._jobs:
            job = self._jobs[job_id]
            job.status = DownloadStatus.COMPLETED
            job.progress_percent = 100.0
            job.destination_path = dest_path
            self.repo.save_download_job(job)

            # Record history & stats
            self.history_service.add_entry(
                url=job.url,
                platform=job.platform,
                title=job.title,
                creator=job.creator,
                quality=job.options.quality,
                format_name=job.options.format,
                file_path=dest_path,
                file_size=job.total_bytes or job.downloaded_bytes,
            )
            self.stats_service.record_download(
                platform=job.platform,
                format_name=job.options.format,
                quality=job.options.quality,
                bytes_downloaded=job.total_bytes or job.downloaded_bytes,
                is_success=True,
            )

            self.job_completed.emit(job)
            logger.info(f"Job {job_id} completed: {dest_path}")

        self.process_queue()

    def _on_worker_failed(self, job_id: str, error_msg: str) -> None:
        if job_id in self._workers:
            del self._workers[job_id]

        if job_id in self._jobs:
            job = self._jobs[job_id]
            retries = self._retry_counts.get(job_id, 0)
            if retries < 3:
                self._retry_counts[job_id] = retries + 1
                job.status = DownloadStatus.WAITING
                logger.warning(f"Retrying job {job_id} (Attempt {retries + 1})")
            else:
                job.status = DownloadStatus.FAILED
                job.error_message = error_msg
                self.stats_service.record_download(
                    platform=job.platform,
                    format_name=job.options.format,
                    quality=job.options.quality,
                    bytes_downloaded=0,
                    is_success=False,
                )
                self.job_failed.emit(job, error_msg)
                logger.error(f"Job {job_id} failed: {error_msg}")

            self.repo.save_download_job(job)
            self.job_updated.emit(job)

        self.process_queue()

    def pause_job(self, job_id: str) -> None:
        if job_id in self._workers:
            self._workers[job_id].cancel()
            del self._workers[job_id]
        if job_id in self._jobs:
            job = self._jobs[job_id]
            job.status = DownloadStatus.PAUSED
            self.repo.save_download_job(job)
            self.job_updated.emit(job)

    def resume_job(self, job_id: str) -> None:
        if job_id in self._jobs:
            job = self._jobs[job_id]
            job.status = DownloadStatus.WAITING
            self.repo.save_download_job(job)
            self.job_updated.emit(job)
            self.process_queue()

    def cancel_job(self, job_id: str) -> None:
        if job_id in self._workers:
            self._workers[job_id].cancel()
            del self._workers[job_id]
        if job_id in self._jobs:
            job = self._jobs[job_id]
            job.status = DownloadStatus.CANCELLED
            self.repo.save_download_job(job)
            self.job_updated.emit(job)

    def retry_job(self, job_id: str) -> None:
        if job_id in self._jobs:
            self._retry_counts[job_id] = 0
            self.resume_job(job_id)

    def pause_all(self) -> None:
        self._is_paused = True
        for job_id in list(self._workers.keys()):
            self.pause_job(job_id)
        self.queue_status_changed.emit(False)

    def resume_all(self) -> None:
        self._is_paused = False
        for job in self._jobs.values():
            if job.status == DownloadStatus.PAUSED:
                job.status = DownloadStatus.WAITING
        self.queue_status_changed.emit(True)
        self.process_queue()

    def cancel_all(self) -> None:
        for job_id in list(self._jobs.keys()):
            self.cancel_job(job_id)

    def get_all_jobs(self) -> List[DownloadJobItem]:
        return list(self._jobs.values())
