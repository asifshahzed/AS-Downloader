"""Custom PySide6 dark-themed update dialogs matching DARK_THEME_QSS UI aesthetics."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QProgressBar,
    QTextEdit,
    QFrame,
    QScrollArea,
    QWidget,
)
from all_downloader.app.constants import APP_NAME, APP_VERSION
from all_downloader.services.update_service import UpdateReleaseInfo


class UpdateAvailableDialog(QDialog):
    """Professional dark theme popup notifying the user of a new application release."""
    
    update_now_signal = Signal()
    remind_later_signal = Signal()
    skip_version_signal = Signal(str)

    def __init__(self, release_info: UpdateReleaseInfo, parent=None):
        super().__init__(parent)
        self.release_info = release_info
        self.setWindowTitle(f"Update Available - {APP_NAME}")
        self.setMinimumSize(540, 480)
        self.resize(580, 520)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Header Card
        header_card = QFrame()
        header_card.setStyleSheet(
            "background-color: #121212; border: 1px solid #262626; border-radius: 12px; padding: 16px;"
        )
        h_layout = QHBoxLayout(header_card)
        h_layout.setContentsMargins(12, 8, 12, 8)

        rocket_lbl = QLabel("🚀")
        rocket_lbl.setStyleSheet("font-size: 32px;")
        h_layout.addWidget(rocket_lbl)

        h_text_box = QVBoxLayout()
        h_text_box.setSpacing(2)

        title_lbl = QLabel("A new version of AS Downloader is available!")
        title_lbl.setStyleSheet("font-size: 16px; font-weight: 800; color: #f8fafc;")
        h_text_box.addWidget(title_lbl)

        subtitle_text = f"Version {self.release_info.version} is ready for installation."
        if self.release_info.is_prerelease:
            subtitle_text += " (Beta Release)"
        
        sub_lbl = QLabel(subtitle_text)
        sub_lbl.setStyleSheet("font-size: 13px; color: #94a3b8;")
        h_text_box.addWidget(sub_lbl)

        h_layout.addLayout(h_text_box, stretch=1)
        layout.addWidget(header_card)

        # Details Metadata Grid
        details_box = QFrame()
        details_box.setStyleSheet(
            "background-color: #000000; border: 1px solid #1f1f1f; border-radius: 10px; padding: 12px;"
        )
        grid_layout = QHBoxLayout(details_box)
        grid_layout.setContentsMargins(10, 8, 10, 8)

        v_curr = QLabel(f"Current Version:\n<b>{APP_VERSION}</b>")
        v_curr.setStyleSheet("color: #a39994; font-size: 12px;")
        grid_layout.addWidget(v_curr)

        v_new = QLabel(f"New Version:\n<b style='color:#70c028;'>{self.release_info.version}</b>")
        v_new.setStyleSheet("font-size: 12px;")
        grid_layout.addWidget(v_new)

        size_mb = f"{self.release_info.matched_asset.size / (1024*1024):.1f} MB" if self.release_info.matched_asset and self.release_info.matched_asset.size else "Unknown"
        v_size = QLabel(f"Download Size:\n<b>{size_mb}</b>")
        v_size.setStyleSheet("color: #a39994; font-size: 12px;")
        grid_layout.addWidget(v_size)

        v_date = QLabel(f"Release Date:\n<b>{self.release_info.published_at or 'Recent'}</b>")
        v_date.setStyleSheet("color: #a39994; font-size: 12px;")
        grid_layout.addWidget(v_date)

        layout.addWidget(details_box)

        # Changelog / Release Notes Card
        notes_hdr = QLabel("📋 What's New in this Release")
        notes_hdr.setStyleSheet("font-size: 14px; font-weight: 700; color: #f5f5f5;")
        layout.addWidget(notes_hdr)

        self.notes_area = QTextEdit()
        self.notes_area.setReadOnly(True)
        self.notes_area.setMarkdown(self.release_info.body or "This update includes performance enhancements and bug fixes.")
        self.notes_area.setStyleSheet(
            "background-color: #000000; border: 1px solid #262626; border-radius: 10px; "
            "color: #e4dfdc; padding: 10px; font-size: 13px;"
        )
        layout.addWidget(self.notes_area, stretch=1)

        # Action Buttons Row
        btn_box = QHBoxLayout()
        btn_box.setSpacing(10)

        btn_skip = QPushButton("🙈 Skip Version")
        btn_skip.setProperty("class", "SecondaryBtn")
        btn_skip.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_skip.clicked.connect(self._on_skip)
        btn_box.addWidget(btn_skip)

        btn_box.addStretch()

        btn_later = QPushButton("⏰ Remind Me Later")
        btn_later.setProperty("class", "SecondaryBtn")
        btn_later.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_later.clicked.connect(self._on_later)
        btn_box.addWidget(btn_later)

        btn_update = QPushButton("🚀 Update Now")
        btn_update.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #70c028, stop:1 #58a01e);
                color: #ffffff;
                font-weight: 800;
                font-size: 13px;
                padding: 10px 22px;
                border-radius: 8px;
                border: none;
            }
            QPushButton:hover {
                background: #81d234;
            }
        """)
        btn_update.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_update.clicked.connect(self._on_update_now)
        btn_box.addWidget(btn_update)

        layout.addLayout(btn_box)

    def _on_update_now(self):
        self.update_now_signal.emit()
        self.accept()

    def _on_later(self):
        self.remind_later_signal.emit()
        self.reject()

    def _on_skip(self):
        self.skip_version_signal.emit(self.release_info.version)
        self.reject()


class UpdateProgressDialog(QDialog):
    """Dialog displaying asynchronous update download progress, speed, ETA, and cancellation."""
    
    cancelled_signal = Signal()

    def __init__(self, version: str, parent=None):
        super().__init__(parent)
        self.version = version
        self.setWindowTitle(f"Downloading Update v{version} - {APP_NAME}")
        self.setFixedSize(480, 240)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowCloseButtonHint)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title_lbl = QLabel(f"Downloading AS Downloader v{self.version}")
        title_lbl.setStyleSheet("font-size: 16px; font-weight: 800; color: #ffffff;")
        layout.addWidget(title_lbl)

        self.sub_lbl = QLabel("Initializing download connection...")
        self.sub_lbl.setStyleSheet("font-size: 12px; color: #a39994;")
        layout.addWidget(self.sub_lbl)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: none;
                background-color: #141414;
                border-radius: 6px;
                height: 14px;
                text-align: center;
                color: #ffffff;
                font-weight: 700;
                font-size: 11px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #70c028, stop:1 #81d234);
                border-radius: 6px;
            }
        """)
        layout.addWidget(self.progress_bar)

        self.stats_lbl = QLabel("0 MB / 0 MB  •  0.0 MB/s  •  ETA: --")
        self.stats_lbl.setStyleSheet("font-size: 12px; color: #70c028; font-weight: 600;")
        layout.addWidget(self.stats_lbl)

        layout.addStretch()

        btn_box = QHBoxLayout()
        btn_box.addStretch()

        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.setProperty("class", "SecondaryBtn")
        self.btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_cancel.clicked.connect(self._on_cancel)
        btn_box.addWidget(self.btn_cancel)

        layout.addLayout(btn_box)

    def update_progress(self, data: dict):
        percent = data.get("percent", 0.0)
        downloaded = data.get("downloaded", 0)
        total = data.get("total", 0)
        speed = data.get("speed_bytes_sec", 0.0)
        eta = data.get("eta_seconds", 0)

        self.progress_bar.setValue(int(percent))

        d_mb = downloaded / (1024 * 1024)
        t_mb = total / (1024 * 1024)
        s_mb = speed / (1024 * 1024)

        self.stats_lbl.setText(f"{d_mb:.1f} MB / {t_mb:.1f} MB  •  {s_mb:.2f} MB/s  •  ETA: {eta}s")

    def _on_cancel(self):
        self.cancelled_signal.emit()
        self.reject()


class AboutDialog(QDialog):
    """About dialog displaying version history, branding, and manual check for updates."""

    check_updates_signal = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"About - {APP_NAME}")
        self.setFixedSize(480, 380)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        card = QFrame()
        card.setStyleSheet("background-color: #000000; border: 1px solid #262626; border-radius: 12px; padding: 20px;")
        c_layout = QVBoxLayout(card)
        c_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        c_layout.setSpacing(8)

        logo_lbl = QLabel("🎬")
        logo_lbl.setStyleSheet("font-size: 42px;")
        logo_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        c_layout.addWidget(logo_lbl)

        title_lbl = QLabel(APP_NAME)
        title_lbl.setStyleSheet("font-size: 20px; font-weight: 800; color: #ffffff;")
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        c_layout.addWidget(title_lbl)

        ver_lbl = QLabel(f"Version {APP_VERSION} (Studio Pro Edition)")
        ver_lbl.setStyleSheet("font-size: 13px; font-weight: 700; color: #70c028;")
        ver_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        c_layout.addWidget(ver_lbl)

        desc_lbl = QLabel("High-Performance Universal Video & Audio Downloader")
        desc_lbl.setStyleSheet("font-size: 12px; color: #a39994;")
        desc_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        c_layout.addWidget(desc_lbl)

        copy_lbl = QLabel("© 2026 Asif Shahzad. All Rights Reserved.")
        copy_lbl.setStyleSheet("font-size: 11px; color: #64748b;")
        copy_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        c_layout.addWidget(copy_lbl)

        layout.addWidget(card)

        btn_box = QHBoxLayout()
        
        btn_check = QPushButton("🔄 Check for Updates")
        btn_check.setProperty("class", "PrimaryBtn")
        btn_check.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_check.clicked.connect(self._on_check)
        btn_box.addWidget(btn_check)

        btn_box.addStretch()

        btn_close = QPushButton("Close")
        btn_close.setProperty("class", "SecondaryBtn")
        btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_close.clicked.connect(self.accept)
        btn_box.addWidget(btn_close)

        layout.addLayout(btn_box)

    def _on_check(self):
        self.check_updates_signal.emit()
        self.accept()
