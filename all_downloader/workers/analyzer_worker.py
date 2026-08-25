"""Background worker thread for URL metadata analysis."""

from PySide6.QtCore import Signal
from all_downloader.workers.base_worker import BaseWorker
from all_downloader.core.analyzer.service import AnalyzerService
from all_downloader.core.models import MediaInfo


class AnalyzerWorker(BaseWorker):
    """Background worker for analyzing media URLs without freezing Qt UI."""

    analysis_completed = Signal(MediaInfo)
    analysis_failed = Signal(str)

    def __init__(self, url: str, analyzer_service: AnalyzerService | None = None, parent=None):
        super().__init__(parent)
        self.url = url
        self.analyzer = analyzer_service or AnalyzerService()

    def run(self):
        self.started.emit()
        try:
            media_info = self.analyzer.analyze(self.url)
            if self.is_cancelled():
                return
            self.analysis_completed.emit(media_info)
        except Exception as err:
            if not self.is_cancelled():
                self.analysis_failed.emit(str(err))
                self.error.emit(str(err))
        finally:
            self.finished.emit()
