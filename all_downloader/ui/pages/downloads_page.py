"""Active Download Queue Page View matching reference UI design."""

from typing import Dict, Optional
from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QFrame,
)

from all_downloader.core.models import DownloadJobItem, DownloadStatus
from all_downloader.ui.widgets.download_item_widget import DownloadItemWidget


class DownloadsPage(QWidget):
    """Active Download Queue Manager Page matching reference screenshot design."""

    pause_job_requested = Signal(str)
    resume_job_requested = Signal(str)
    cancel_job_requested = Signal(str)
    retry_job_requested = Signal(str)

    pause_all_requested = Signal()
    resume_all_requested = Signal()
    cancel_all_requested = Signal()
    clear_completed_requested = Signal()
    view_history_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._jobs: Dict[str, DownloadJobItem] = {}
        self._item_widgets: Dict[str, DownloadItemWidget] = {}
        self._init_ui()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(28, 24, 28, 24)
        main_layout.setSpacing(20)

        # 1. Header Section Container
        header_container = QWidget()
        header_container.setStyleSheet("background: transparent;")
        header_vbox = QVBoxLayout(header_container)
        header_vbox.setContentsMargins(0, 0, 0, 0)
        header_vbox.setSpacing(10)

        header_top_row = QHBoxLayout()
        header_top_row.setSpacing(12)

        # Left Header Title & Subtitle Box
        title_box = QVBoxLayout()
        title_box.setSpacing(2)

        title_row = QHBoxLayout()
        title_row.setSpacing(8)

        icon_label = QLabel("📈")
        icon_label.setStyleSheet("font-size: 24px;")
        title_row.addWidget(icon_label)

        title = QLabel("Active Download Queue")
        title.setStyleSheet("font-size: 22px; font-weight: 800; color: #ffffff; letter-spacing: -0.3px;")
        title_row.addWidget(title)
        title_row.addStretch()

        title_box.addLayout(title_row)

        subtitle = QLabel("Real-time download speeds, progress bars, and queue controls")
        subtitle.setStyleSheet("font-size: 12px; color: #8c827c; font-weight: 500;")
        title_box.addWidget(subtitle)

        header_top_row.addLayout(title_box, stretch=1)

        # Right Action Toolbar Buttons
        actions_row = QHBoxLayout()
        actions_row.setSpacing(6)

        self.btn_view_history = QPushButton("📜 History")
        self.btn_view_history.setProperty("class", "QueueHeaderBtn")
        self.btn_view_history.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_view_history.clicked.connect(self.view_history_requested.emit)
        actions_row.addWidget(self.btn_view_history)

        self.btn_resume_all = QPushButton("▶ Resume All")
        self.btn_resume_all.setProperty("class", "QueueHeaderBtn")
        self.btn_resume_all.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_resume_all.clicked.connect(self.resume_all_requested.emit)
        actions_row.addWidget(self.btn_resume_all)

        self.btn_pause_all = QPushButton("⏸ Pause All")
        self.btn_pause_all.setProperty("class", "QueueHeaderBtn")
        self.btn_pause_all.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_pause_all.clicked.connect(self.pause_all_requested.emit)
        actions_row.addWidget(self.btn_pause_all)

        self.btn_clear_completed = QPushButton("🧹 Clear Completed")
        self.btn_clear_completed.setProperty("class", "QueueHeaderBtn")
        self.btn_clear_completed.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_clear_completed.clicked.connect(self._on_clear_completed)
        actions_row.addWidget(self.btn_clear_completed)

        header_top_row.addLayout(actions_row)
        header_vbox.addLayout(header_top_row)
        main_layout.addWidget(header_container)

        # 2. Scroll Area Container for Queue Item Cards
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll_area.setStyleSheet("background-color: transparent;")

        self.queue_container = QWidget()
        self.queue_container.setStyleSheet("background-color: transparent;")
        self.queue_layout = QVBoxLayout(self.queue_container)
        self.queue_layout.setContentsMargins(0, 0, 0, 0)
        self.queue_layout.setSpacing(12)

        # Empty State Placeholder Frame
        self.empty_card = QFrame()
        self.empty_card.setProperty("class", "QueueCard")
        empty_layout = QVBoxLayout(self.empty_card)
        empty_layout.setContentsMargins(40, 48, 40, 48)
        empty_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        empty_icon = QLabel("⚡")
        empty_icon.setStyleSheet("font-size: 36px; color: #4a3a33; margin-bottom: 8px;")
        empty_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.addWidget(empty_icon)

        empty_title = QLabel("No Active Downloads in Queue")
        empty_title.setStyleSheet("font-size: 16px; font-weight: 700; color: #f5f5f5;")
        empty_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.addWidget(empty_title)

        empty_sub = QLabel("Paste a URL in Quick Download or add batch links to start downloading.")
        empty_sub.setStyleSheet("font-size: 13px; color: #8c827c; margin-top: 4px;")
        empty_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.addWidget(empty_sub)

        self.queue_layout.addWidget(self.empty_card)
        self.queue_layout.addStretch()

        self.scroll_area.setWidget(self.queue_container)
        main_layout.addWidget(self.scroll_area, stretch=1)

    def update_or_add_job(self, job: DownloadJobItem) -> None:
        self._jobs[job.id] = job

        if self.empty_card.isVisible():
            self.empty_card.setVisible(False)

        if job.id in self._item_widgets:
            widget = self._item_widgets[job.id]
            widget.update_job(job)
        else:
            widget = DownloadItemWidget(job)
            widget.pause_requested.connect(self.pause_job_requested.emit)
            widget.resume_requested.connect(self.resume_job_requested.emit)
            widget.cancel_requested.connect(self._on_cancel_job)
            widget.retry_requested.connect(self.retry_job_requested.emit)

            self._item_widgets[job.id] = widget
            # Insert before the bottom stretch spacer
            self.queue_layout.insertWidget(self.queue_layout.count() - 1, widget)

    def _on_cancel_job(self, job_id: str):
        self.cancel_job_requested.emit(job_id)
        self._remove_job_widget(job_id)

    def _remove_job_widget(self, job_id: str):
        if job_id in self._item_widgets:
            widget = self._item_widgets.pop(job_id)
            self.queue_layout.removeWidget(widget)
            widget.deleteLater()

        if job_id in self._jobs:
            del self._jobs[job_id]

        if not self._item_widgets:
            self.empty_card.setVisible(True)

    def _on_clear_completed(self):
        completed_ids = [
            j_id for j_id, job in self._jobs.items()
            if job.status == DownloadStatus.COMPLETED
        ]
        for c_id in completed_ids:
            self._remove_job_widget(c_id)

        self.clear_completed_requested.emit()
