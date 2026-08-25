"""Sidebar navigation bar widget matching reference design."""

import yt_dlp
from pathlib import Path
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QButtonGroup,
    QFrame,
)
from all_downloader.app.constants import APP_VERSION


class NavBar(QWidget):
    """Left sidebar navigation widget styled for AS Downloader Studio Pro."""

    page_changed = Signal(int)

    NAV_ITEMS = [
        ("Quick Download", "⚡"),
        ("Bulk URLs", "📁"),
        ("Channel / Playlist", "📺"),
        ("Active Queue", "⚡"),
        ("Download History", "📜"),
        ("Settings & Cookies", "⚙️"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("SidebarNavBar")
        self.setFixedWidth(240)
        self._buttons = []
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 16, 12, 16)
        layout.setSpacing(6)

        # App Logo & Branding Header
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(8, 0, 8, 12)
        header_layout.setSpacing(10)

        logo_label = QLabel()
        logo_path = Path(__file__).resolve().parent.parent.parent / "resources" / "as_downloader_app_icon.png"
        if logo_path.exists():
            logo_pix = QPixmap(str(logo_path)).scaled(
                32, 32, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
            )
            logo_label.setPixmap(logo_pix)
        else:
            logo_label.setText("⚡")
            logo_label.setStyleSheet("font-size: 24px;")

        header_layout.addWidget(logo_label)

        title_layout = QVBoxLayout()
        title_layout.setSpacing(0)

        brand_title = QLabel("AS DOWNLOADER")
        brand_title.setObjectName("SidebarBrandTitle")

        brand_sub = QLabel("Pro Media Downloader")
        brand_sub.setObjectName("SidebarBrandSub")

        title_layout.addWidget(brand_title)
        title_layout.addWidget(brand_sub)

        header_layout.addLayout(title_layout, stretch=1)
        layout.addLayout(header_layout)

        # Navigation Category Separator
        nav_sep = QLabel("NAVIGATION")
        nav_sep.setObjectName("SidebarNavHeader")
        layout.addWidget(nav_sep)

        # Navigation Button Group
        self.btn_group = QButtonGroup(self)
        self.btn_group.setExclusive(True)

        for index, (text, icon_symbol) in enumerate(self.NAV_ITEMS):
            btn = QPushButton(f"{icon_symbol}  {text}")
            btn.setObjectName("SidebarNavButton")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            if index == 0:
                btn.setChecked(True)

            self.btn_group.addButton(btn, index)
            layout.addWidget(btn)
            self._buttons.append(btn)

        layout.addStretch()

        # App Version Status Card at Bottom
        status_card = QFrame()
        status_card.setObjectName("SidebarEngineCard")
        status_layout = QHBoxLayout(status_card)
        status_layout.setContentsMargins(10, 8, 10, 8)
        status_layout.setSpacing(8)

        dot_label = QLabel("●")
        dot_label.setObjectName("EngineStatusDot")
        status_layout.addWidget(dot_label)

        info_layout = QVBoxLayout()
        info_layout.setSpacing(1)

        eng_title = QLabel(f"v{APP_VERSION}")
        eng_title.setObjectName("EngineStatusTitle")
        info_layout.addWidget(eng_title)

        ytdlp_ver = getattr(yt_dlp, "__version__", "2024.07.16")
        eng_sub = QLabel(f"yt-dlp v{ytdlp_ver}")
        eng_sub.setObjectName("EngineStatusSub")
        info_layout.addWidget(eng_sub)

        status_layout.addLayout(info_layout, stretch=1)

        refresh_btn = QPushButton("🔄")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: none;
                color: #8c827c;
                font-size: 11px;
                padding: 2px;
            }
            QPushButton:hover {
                color: #f07044;
            }
        """)
        refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        status_layout.addWidget(refresh_btn)

        layout.addWidget(status_card)

        self.btn_group.idClicked.connect(self.page_changed.emit)

    def set_active_page(self, index: int) -> None:
        if 0 <= index < len(self._buttons):
            self._buttons[index].setChecked(True)

    def set_compact_mode(self, compact: bool) -> None:
        """Switch sidebar between full (230px) and compact (170px) modes for responsive layouts."""
        if compact:
            self.setMinimumWidth(170)
            self.setMaximumWidth(170)
            for idx, (name, icon) in enumerate(self.NAV_ITEMS):
                # Compact button labels
                self._buttons[idx].setText(f" {icon} {name}")
                self._buttons[idx].setStyleSheet("font-size: 12px; padding: 8px 8px;")
        else:
            self.setMinimumWidth(230)
            self.setMaximumWidth(230)
            for idx, (name, icon) in enumerate(self.NAV_ITEMS):
                self._buttons[idx].setText(f"  {icon}   {name}")
                self._buttons[idx].setStyleSheet("font-size: 13px; padding: 10px 14px;")

