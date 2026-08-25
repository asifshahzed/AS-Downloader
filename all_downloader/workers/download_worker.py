"""Background worker thread for downloading media."""

from typing import Dict, Any, Optional
from PySide6.QtCore import Signal
from all_downloader.workers.base_worker import BaseWorker
from all_downloader.core.downloader.engine import DownloadEngine
from all_downloader.core.models import DownloadJobItem, DownloadStatus


class DownloadWorker(BaseWorker):
    """Background worker executing individual download jobs in QThread."""

    progress_updated = Signal(dict)
    download_completed = Signal(str, str)  # job_id, destination_file_path
    download_failed = Signal(str, str)     # job_id, error_message

    def __init__(
        self,
        job: DownloadJobItem,
        download_engine: Optional[DownloadEngine] = None,
        parent=None,
    ):
        super().__init__(parent)
        self.job = job
        self.engine = download_engine or DownloadEngine()

    def run(self):
        self.started.emit()
        try:
            def _progress_cb(data: Dict[str, Any]):
                if self.is_cancelled():
                    raise RuntimeError("Download cancelled by user.")
                data["job_id"] = self.job.id
                self.progress_updated.emit(data)

            dest_path = self.engine.download(
                options=self.job.options,
                progress_callback=_progress_cb,
                cancel_check=self.is_cancelled,
            )

            if not self.is_cancelled():
                self.download_completed.emit(self.job.id, dest_path)

        except Exception as err:
            if not self.is_cancelled():
                self.download_failed.emit(self.job.id, str(err))
                self.error.emit(str(err))
        finally:
            self.finished.emit()
