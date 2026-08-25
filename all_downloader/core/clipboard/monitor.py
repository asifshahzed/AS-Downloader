"""Clipboard monitoring listener using PySide6 signals."""

from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QApplication
from all_downloader.utils.validators import is_valid_url


class ClipboardMonitor(QObject):
    """Monitors system clipboard for valid public media URLs."""

    url_detected = Signal(str)

    def __init__(self, parent: QObject | None = None):
        super().__init__(parent)
        self._enabled = False
        self._last_url = ""

    def set_enabled(self, enabled: bool) -> None:
        """Enable or disable clipboard monitoring."""
        self._enabled = enabled
        clipboard = QApplication.clipboard()
        if not clipboard:
            return

        if enabled:
            clipboard.dataChanged.connect(self._on_clipboard_changed)
        else:
            try:
                clipboard.dataChanged.disconnect(self._on_clipboard_changed)
            except Exception:
                pass

    def _on_clipboard_changed(self) -> None:
        if not self._enabled:
            return

        clipboard = QApplication.clipboard()
        if not clipboard:
            return

        text = clipboard.text().strip()
        if text and text != self._last_url and is_valid_url(text):
            self._last_url = text
            self.url_detected.emit(text)
