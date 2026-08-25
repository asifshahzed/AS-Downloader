"""Base Qt Thread Worker class."""

from PySide6.QtCore import QThread, Signal


class BaseWorker(QThread):
    """Abstract base worker thread emitting standard execution signals."""

    started = Signal()
    finished = Signal()
    error = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._is_cancelled = False

    def cancel(self):
        self._is_cancelled = True

    def is_cancelled(self) -> bool:
        return self._is_cancelled
