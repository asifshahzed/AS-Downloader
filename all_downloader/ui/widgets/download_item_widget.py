"""Interactive download item card widget matching reference UI design."""

import os
from PySide6.QtCore import Signal, Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QFrame,
)
from all_downloader.core.models import DownloadJobItem, DownloadStatus
from all_downloader.utils.formatting import format_bytes, format_speed, format_eta


class DownloadItemWidget(QFrame):
    """Row card widget representing a single download item in Active Queue."""

    pause_requested = Signal(str)
    resume_requested = Signal(str)
    cancel_requested = Signal(str)
    retry_requested = Signal(str)

    def __init__(self, job: DownloadJobItem, parent=None):
        super().__init__(parent)
        self.job_id = job.id
        self.job = job
        self._init_ui(job)

    def _init_ui(self, job: DownloadJobItem):
        self.setProperty("class", "QueueCard")
        self.setMinimumHeight(80)

        card_layout = QHBoxLayout(self)
        card_layout.setContentsMargins(14, 12, 16, 12)
        card_layout.setSpacing(14)

        # 1. Left Media Thumbnail Frame
        self.thumb_frame = QFrame()
        self.thumb_frame.setProperty("class", "ThumbnailFrame")
        self.thumb_frame.setFixedSize(72, 48)
        thumb_layout = QVBoxLayout(self.thumb_frame)
        thumb_layout.setContentsMargins(0, 0, 0, 0)
        thumb_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.thumb_label = QLabel("🎬")
        self.thumb_label.setStyleSheet("font-size: 20px; color: #a89c95;")
        self.thumb_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        thumb_layout.addWidget(self.thumb_label)

        card_layout.addWidget(self.thumb_frame)

        # 2. Center Content Layout (Title, Clean Progress Bar, Stats)
        center_layout = QVBoxLayout()
        center_layout.setSpacing(6)

        # Row 1: Clean Title (setMinimumWidth(0) ensures text truncates rather than overlapping layout)
        self.title_label = QLabel(job.title)
        self.title_label.setStyleSheet("font-weight: 700; font-size: 13px; color: #ffffff;")
        self.title_label.setWordWrap(False)
        self.title_label.setMinimumWidth(0)
        center_layout.addWidget(self.title_label)

        # Row 2: Sleek Progress Bar (Hide internal text overlay to prevent overlap)
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(int(job.progress_percent))
        self.progress_bar.setFixedHeight(6)
        self.progress_bar.setTextVisible(False)  # Prevents internal text overlap
        center_layout.addWidget(self.progress_bar)

        # Row 3: Stats Text (Speed • ETA • Downloaded / Total)
        self.stats_label = QLabel("0 B/s  •  ETA: --:--  •  0 B")
        self.stats_label.setStyleSheet("color: #8c827c; font-size: 11px; font-weight: 600;")
        self.stats_label.setWordWrap(False)
        self.stats_label.setMinimumWidth(0)
        center_layout.addWidget(self.stats_label)

        card_layout.addLayout(center_layout, stretch=1)

        # 3. Right Section (Percentage Text + Control Buttons)
        right_layout = QHBoxLayout()
        right_layout.setSpacing(12)
        right_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        # Clean Percentage Display (e.g. 19%)
        self.percent_label = QLabel(f"{int(job.progress_percent)}%")
        self.percent_label.setProperty("class", "QueuePercent")
        self.percent_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        right_layout.addWidget(self.percent_label)

        # Action Buttons Layout
        btn_box = QHBoxLayout()
        btn_box.setSpacing(6)

        # Toggle Pause / Resume
        self.btn_toggle = QPushButton("⏸")
        self.btn_toggle.setProperty("class", "CardActionBtn")
        self.btn_toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_toggle.setToolTip("Pause / Resume Download")
        self.btn_toggle.clicked.connect(self._on_toggle_clicked)
        btn_box.addWidget(self.btn_toggle)

        # Cancel / Delete Button
        self.btn_cancel = QPushButton("✕")
        self.btn_cancel.setProperty("class", "CardActionBtn")
        self.btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_cancel.setToolTip("Cancel & Remove")
        self.btn_cancel.clicked.connect(lambda: self.cancel_requested.emit(self.job_id))
        btn_box.addWidget(self.btn_cancel)

        # Play File Button (visible when completed)
        self.btn_play = QPushButton("🎬")
        self.btn_play.setProperty("class", "CardActionBtn")
        self.btn_play.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_play.setToolTip("Play Downloaded Media")
        self.btn_play.clicked.connect(self._on_play_file)
        self.btn_play.setVisible(False)
        btn_box.addWidget(self.btn_play)

        # Open Folder Button (visible when completed)
        self.btn_open = QPushButton("📂")
        self.btn_open.setProperty("class", "CardActionBtn")
        self.btn_open.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_open.setToolTip("Open Destination Folder")
        self.btn_open.clicked.connect(self._on_open_folder)
        self.btn_open.setVisible(False)
        btn_box.addWidget(self.btn_open)

        right_layout.addLayout(btn_box)
        card_layout.addLayout(right_layout)

        self.update_job(job)

    def update_job(self, job: DownloadJobItem) -> None:
        self.job = job
        self.title_label.setText(job.title)
        self.progress_bar.setValue(int(job.progress_percent))
        self.percent_label.setText(f"{int(job.progress_percent)}%")

        downloaded_str = format_bytes(job.downloaded_bytes)
        total_str = format_bytes(job.total_bytes) if job.total_bytes > 0 else "Calculating..."
        speed_str = format_speed(job.speed_bytes_sec) if job.status == DownloadStatus.DOWNLOADING else "0 B/s"
        eta_str = format_eta(job.eta_seconds) if job.status == DownloadStatus.DOWNLOADING else "00:00"

        self.stats_label.setText(f"{speed_str}  •  ETA {eta_str}  •  {downloaded_str} / {total_str}")

        # Thumbnail icon based on format
        fmt = (job.options.format if job.options else "").lower()
        if fmt in ["mp3", "m4a", "wav", "flac"]:
            self.thumb_label.setText("🎵")
        else:
            self.thumb_label.setText("🎬")

        # Handle UI control buttons per download status
        if job.status == DownloadStatus.COMPLETED:
            self.btn_toggle.setVisible(False)
            self.btn_cancel.setVisible(True)
            self.btn_play.setVisible(True)
            self.btn_open.setVisible(True)
        elif job.status == DownloadStatus.FAILED:
            self.btn_toggle.setText("🔄")
            self.btn_toggle.setVisible(True)
            self.btn_cancel.setVisible(True)
            self.btn_play.setVisible(False)
            self.btn_open.setVisible(False)
        elif job.status == DownloadStatus.PAUSED:
            self.btn_toggle.setText("▶")
            self.btn_toggle.setVisible(True)
            self.btn_cancel.setVisible(True)
            self.btn_play.setVisible(False)
            self.btn_open.setVisible(False)
        else:
            self.btn_toggle.setText("⏸")
            self.btn_toggle.setVisible(True)
            self.btn_cancel.setVisible(True)
            self.btn_play.setVisible(False)
            self.btn_open.setVisible(False)

    def _on_toggle_clicked(self):
        if self.job.status == DownloadStatus.FAILED:
            self.retry_requested.emit(self.job_id)
        elif self.job.status == DownloadStatus.PAUSED:
            self.resume_requested.emit(self.job_id)
        else:
            self.pause_requested.emit(self.job_id)

    def _on_play_file(self):
        if self.job and self.job.destination_path and os.path.exists(self.job.destination_path):
            QDesktopServices.openUrl(QUrl.fromLocalFile(self.job.destination_path))

    def _on_open_folder(self):
        if self.job and self.job.destination_path and os.path.exists(self.job.destination_path):
            folder = os.path.dirname(self.job.destination_path)
            QDesktopServices.openUrl(QUrl.fromLocalFile(folder))
