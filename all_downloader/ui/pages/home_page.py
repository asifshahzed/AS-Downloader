"""Home Page View with Quick Single Download input, Supported platforms badges, and Analyzed media card."""

from PySide6.QtCore import Signal, Qt, QTimer
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QFrame,
    QMessageBox,
    QScrollArea,
)

from all_downloader.ui.widgets.flow_layout import FlowLayout
from all_downloader.ui.widgets.media_card import MediaCardWidget
from all_downloader.core.models import MediaInfo, DownloadOptions
from all_downloader.utils.validators import is_valid_url


class HomePage(QWidget):
    """Quick Single Download Page styled identical to reference UI."""

    analyze_url_requested = Signal(str)
    start_download_requested = Signal(DownloadOptions, str, str, str)  # options, title, platform, creator
    view_history_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_media_info: MediaInfo | None = None
        self._last_analyzed_url: str = ""
        self._init_ui()

    def _init_ui(self):
        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)

        scroll_area = QScrollArea(self)
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setStyleSheet("QScrollArea { background: transparent; border: none; }")

        content_widget = QWidget()
        content_widget.setStyleSheet("background: transparent;")
        main_layout = QVBoxLayout(content_widget)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(16)

        # Top Header Bar with Title & Quick History Button
        top_header_layout = QHBoxLayout()
        top_header_layout.setSpacing(12)

        self.header_title = QLabel("Universal Video Downloader")
        self.header_title.setStyleSheet("font-size: 26px; font-weight: 800; color: #ffffff;")
        self.header_title.setMinimumWidth(0)
        top_header_layout.addWidget(self.header_title, stretch=1)

        # Quick History Button
        self.btn_view_history = QPushButton("📜 Download History")
        self.btn_view_history.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_view_history.setStyleSheet("""
            QPushButton {
                background-color: #000000;
                color: #e4dfdc;
                font-weight: 700;
                font-size: 12px;
                padding: 8px 14px;
                border-radius: 8px;
                border: 1px solid #262626;
            }
            QPushButton:hover {
                background-color: #141414;
                color: #70c028;
                border-color: #70c028;
            }
        """)
        self.btn_view_history.clicked.connect(self.view_history_requested.emit)
        top_header_layout.addWidget(self.btn_view_history)

        main_layout.addLayout(top_header_layout)

        # URL Input & Integrated Download Bar Container Row
        input_bar_row = QHBoxLayout()
        input_bar_row.setSpacing(0)

        input_card = QFrame()
        input_card.setObjectName("LinkInputContainer")
        input_card.setStyleSheet("""
            QFrame#LinkInputContainer {
                background-color: #000000;
                border: 2px solid #70c028;
                border-radius: 12px;
            }
        """)
        input_layout = QHBoxLayout(input_card)
        input_layout.setContentsMargins(12, 6, 6, 6)
        input_layout.setSpacing(8)

        # Input Field
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://youtu.be/SSamlvsAlG0?si=nPP4J9-UaSZg9xRj")
        self.url_input.setStyleSheet("""
            QLineEdit {
                border: none;
                background: transparent;
                font-size: 14px;
                color: #ffffff;
                padding: 4px 2px;
            }
        """)
        self.url_input.setMinimumWidth(0)
        self.url_input.returnPressed.connect(self._on_analyze)
        self.url_input.textChanged.connect(self._on_url_text_changed)
        input_layout.addWidget(self.url_input, stretch=1)

        # Clear Input Button (✕)
        self.btn_clear = QPushButton("✕")
        self.btn_clear.setToolTip("Clear input field")
        self.btn_clear.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: none;
                color: #8c827c;
                font-size: 16px;
                font-weight: bold;
                padding: 4px 8px;
            }
            QPushButton:hover {
                color: #f07044;
            }
        """)
        self.btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_clear.clicked.connect(self._on_clear_input)
        input_layout.addWidget(self.btn_clear)

        # Paste Clipboard Button inside input bar
        self.btn_paste = QPushButton("📋 Paste")
        self.btn_paste.setToolTip("Paste link from clipboard")
        self.btn_paste.setStyleSheet("""
            QPushButton {
                background-color: #000000;
                color: #e4dfdc;
                font-weight: 600;
                font-size: 12px;
                padding: 7px 12px;
                border-radius: 7px;
                border: 1px solid #262626;
            }
            QPushButton:hover {
                background-color: #141414;
                color: #ffffff;
                border-color: #70c028;
            }
        """)
        self.btn_paste.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_paste.clicked.connect(self._on_paste_clipboard)
        input_layout.addWidget(self.btn_paste)

        # Integrated Green Download / Analyze Button
        self.btn_analyze = QPushButton("Analyze")
        self.btn_analyze.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_analyze.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #70c028, stop:1 #5bb318);
                color: #ffffff;
                font-weight: 800;
                font-size: 14px;
                padding: 10px 24px;
                border-radius: 8px;
                border: none;
                min-width: 100px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #81d234, stop:1 #67c320);
            }
            QPushButton:disabled {
                background: #1e2618;
                color: #5c6c4c;
            }
        """)
        self.btn_analyze.clicked.connect(self._on_analyze)
        input_layout.addWidget(self.btn_analyze)

        input_bar_row.addWidget(input_card, stretch=1)
        main_layout.addLayout(input_bar_row)

        # Supported Platforms Badges Container (Responsive Flow Layout)
        self.supported_container = QWidget()
        self.supported_container.setStyleSheet("background: transparent;")
        supp_flow = FlowLayout(self.supported_container, margin=0, h_spacing=8, v_spacing=8)

        sup_label = QLabel("Supported")
        sup_label.setStyleSheet("color: #8c827c; font-size: 11px; font-weight: 700; margin-right: 4px;")
        supp_flow.addWidget(sup_label)

        all_chips = [
            ("YouTube", "🔴"),
            ("Instagram", "📸"),
            ("Facebook", "📘"),
            ("TikTok", "🎵"),
            ("X / Twitter", "𝕏"),
            ("Pinterest", "📌"),
            ("1000+ Sites", "🌐"),
        ]

        self._chip_labels = []
        for name, icon in all_chips:
            chip = QLabel(f" {icon}  {name} ")
            chip.setProperty("class", "PlatformBadge")
            chip.setStyleSheet("font-size: 11px; padding: 4px 8px;")
            supp_flow.addWidget(chip)
            self._chip_labels.append(chip)

        main_layout.addWidget(self.supported_container)

        # Loading / Status Label
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #f07044; font-weight: 600; font-size: 13px;")
        main_layout.addWidget(self.status_label)

        # Auto Timer for input auto-detect
        self._auto_timer = QTimer(self)
        self._auto_timer.setSingleShot(True)
        self._auto_timer.timeout.connect(self._trigger_auto_analysis)

        # Media Card Result Container
        self.media_card = MediaCardWidget()
        self.media_card.start_download.connect(self._on_card_download)
        self.media_card.add_to_queue.connect(self._on_card_add_queue)
        self.media_card.setVisible(False)
        main_layout.addWidget(self.media_card)

        main_layout.addStretch()
        scroll_area.setWidget(content_widget)
        page_layout.addWidget(scroll_area)

    def set_loading(self, loading: bool, message: str = ""):
        self.btn_analyze.setEnabled(not loading)
        self.status_label.setText(message)

    def display_media_info(self, media_info: MediaInfo):
        self.current_media_info = media_info
        self.set_loading(False, "")
        self.media_card.set_media_info(media_info)
        self.media_card.setVisible(True)

    def display_error(self, error_msg: str):
        self.set_loading(False, "")
        QMessageBox.critical(self, "Analysis Failed", f"Could not analyze URL.\n\nReason:\n{error_msg}")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        w = event.size().width()
        if w < 780:
            self.header_title.setStyleSheet("font-size: 19px; font-weight: 800; color: #ffffff;")
            self.btn_view_history.setText("📜 History")
        else:
            self.header_title.setStyleSheet("font-size: 26px; font-weight: 800; color: #ffffff;")
            self.btn_view_history.setText("📜 Download History")

    def _on_clear_input(self):
        self.url_input.clear()
        self._last_analyzed_url = ""
        self.media_card.setVisible(False)
        self.status_label.setText("")

    def _on_paste_clipboard(self):
        cb = QApplication.clipboard()
        text = cb.text().strip()
        if text:
            self.url_input.setText(text)
            self._on_analyze()

    def _on_url_text_changed(self, text: str):
        url = text.strip()
        if not url:
            self._auto_timer.stop()
            self._last_analyzed_url = ""
            self.media_card.setVisible(False)
            self.status_label.setText("")
            return

        if is_valid_url(url) and url != self._last_analyzed_url:
            self._auto_timer.start(400)

    def _trigger_auto_analysis(self):
        url = self.url_input.text().strip()
        if is_valid_url(url) and url != self._last_analyzed_url:
            self._last_analyzed_url = url
            self.set_loading(True, "⚡ Link detected! Analyzing media...")
            self.media_card.setVisible(False)
            self.analyze_url_requested.emit(url)

    def _on_analyze(self):
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "Input Required", "Please enter or paste a valid URL.")
            return
        if not is_valid_url(url):
            QMessageBox.warning(self, "Invalid URL", "The string entered is not a valid HTTP/HTTPS URL.")
            return

        self._last_analyzed_url = url
        self.set_loading(True, "⏳ Analyzing URL with yt-dlp engine...")
        self.media_card.setVisible(False)
        self.analyze_url_requested.emit(url)

    def _on_card_download(self, options: DownloadOptions):
        if self.current_media_info:
            self.start_download_requested.emit(
                options,
                self.current_media_info.title,
                self.current_media_info.platform,
                self.current_media_info.creator or "Unknown Creator",
            )

    def _on_card_add_queue(self, options: DownloadOptions):
        if self.current_media_info:
            self.start_download_requested.emit(
                options,
                self.current_media_info.title,
                self.current_media_info.platform,
                self.current_media_info.creator or "Unknown Creator",
            )
