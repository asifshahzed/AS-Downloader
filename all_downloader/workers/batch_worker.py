"""Background worker thread for batch URL processing."""

from typing import List
from PySide6.QtCore import Signal
from all_downloader.workers.base_worker import BaseWorker
from all_downloader.core.analyzer.service import AnalyzerService
from all_downloader.core.models import MediaInfo


class BatchWorker(BaseWorker):
    """Background worker analyzing a list of URLs sequentially or concurrently."""

    media_analyzed = Signal(MediaInfo)
    url_failed = Signal(str, str)
    batch_finished = Signal(int, int)  # total_success, total_failed

    def __init__(self, urls: List[str], analyzer_service: AnalyzerService | None = None, parent=None):
        super().__init__(parent)
        self.urls = urls
        self.analyzer = analyzer_service or AnalyzerService()

    def run(self):
        self.started.emit()
        success_count = 0
        failed_count = 0

        for url in self.urls:
            if self.is_cancelled():
                break
            try:
                info = self.analyzer.analyze(url)
                self.media_analyzed.emit(info)
                success_count += 1
            except Exception as err:
                self.url_failed.emit(url, str(err))
                failed_count += 1

        self.batch_finished.emit(success_count, failed_count)
        self.finished.emit()
