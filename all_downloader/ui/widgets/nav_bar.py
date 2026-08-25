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
        self.setObjectName("NavSidebar")
        self._buttons = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 14, 8, 14)
        layout.setSpacing(4)

        # Brand Header Section
        brand_container = QWidget()
        brand_container.setObjectName("BrandBox")
        brand_layout = QHBoxLayout(brand_container)
        brand_layout.setContentsMargins(4, 4, 4, 12)
        brand_layout.setSpacing(10)

        # Icon Logo Square using Logo 2
        logo_label = QLabel()
        logo_label.setObjectName("BrandLogo")
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        logo_path = Path(__file__).resolve().parent.parent / "resources" / "as_downloader_header_logo.png"
        if not logo_path.exists():
            logo_path = Path(__file__).resolve().parent.parent.parent / "resources" / "as_downloader_header_logo.png"

        if logo_path.exists():
            pix = QPixmap(str(logo_path))
            if not pix.isNull():
                logo_label.setPixmap(
                    pix.scaled(
                        38, 38,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                )

        brand_layout.addWidget(logo_label)

        # Title & Badge Stack
        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)

        title_label = QLabel("AS Downloader")
        title_label.setObjectName("BrandTitle")
        text_layout.addWidget(title_label)

        badge_label = QLabel("STUDIO PRO")
        badge_label.setObjectName("BrandBadge")
        badge_label.setFixedHeight(16)
        text_layout.addWidget(badge_label, alignment=Qt.AlignmentFlag.AlignLeft)

        brand_layout.addLayout(text_layout)
        brand_layout.addStretch()

        layout.addWidget(brand_container)

        # Navigation Buttons Group
        self.btn_group = QButtonGroup(self)
        self.btn_group.setExclusive(True)

        for index, (name, icon) in enumerate(self.NAV_ITEMS):
            btn = QPushButton(f"  {icon}   {name}")
            btn.setProperty("class", "NavBtn")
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
