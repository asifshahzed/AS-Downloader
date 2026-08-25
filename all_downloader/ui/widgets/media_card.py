"""Media information preview card widget showing extracted YouTube & platform video resolutions."""

import requests
from typing import Dict, List, Tuple
from PySide6.QtCore import Signal, Qt, QThread, QUrl
from PySide6.QtGui import QPixmap, QImage, QDesktopServices
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QFileDialog,
    QFrame,
    QButtonGroup,
    QScrollArea,
    QMenu,
)
from all_downloader.core.models import MediaInfo, DownloadOptions, FormatType
from all_downloader.utils.formatting import format_duration
from all_downloader.ui.widgets.flow_layout import FlowLayout


class ImageLoaderThread(QThread):
    """Background thread for loading thumbnail images cleanly."""
    image_loaded = Signal(QPixmap)

    def __init__(self, url: str, parent=None):
        super().__init__(parent)
        self.url = url

    def run(self):
        try:
            resp = requests.get(self.url, timeout=5)
            if resp.status_code == 200:
                img = QImage()
                img.loadFromData(resp.content)
                pixmap = QPixmap.fromImage(img)
                if not pixmap.isNull():
                    self.image_loaded.emit(pixmap)
        except Exception:
            pass


class MediaCardWidget(QWidget):
    """Card displaying extracted media info, dynamically fetched resolution options, and green Download dropdown."""

    start_download = Signal(DownloadOptions)
    add_to_queue = Signal(DownloadOptions)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.media_info: MediaInfo | None = None
        self._image_thread: ImageLoaderThread | None = None
        self._selected_quality: str = "best"
        self._selected_format: str = "mp4"
        self._is_audio_only: bool = False
        self._pill_configs: List[Tuple[str, str, str, bool]] = []
        self._init_ui()

    def _init_ui(self):
        self.setProperty("class", "CardWidget")

        self.main_layout = QHBoxLayout(self)
        self.main_layout.setContentsMargins(18, 18, 18, 18)
        self.main_layout.setSpacing(20)
        self.is_horizontal_card = True

        # Thumbnail Container
        self.thumb_container = QFrame()
        self.thumb_container.setFixedSize(260, 146)
        self.thumb_container.setStyleSheet("background-color: #000000; border-radius: 10px; border: 1px solid #1f1f1f;")

        thumb_box = QVBoxLayout(self.thumb_container)
        thumb_box.setContentsMargins(0, 0, 0, 0)

        self.thumb_label = QLabel(self.thumb_container)
        self.thumb_label.setFixedSize(260, 146)
        self.thumb_label.setScaledContents(True)
        self.thumb_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.thumb_label.setText("No Thumbnail")
        self.thumb_label.setStyleSheet("color: #8c827c; font-size: 12px;")

        # Overlaid Duration Badge
        self.duration_badge = QLabel("0:00", self.thumb_container)
        self.duration_badge.setStyleSheet(
            "background-color: rgba(0, 0, 0, 0.85); color: #ffffff; font-weight: 700; "
            "font-size: 11px; padding: 2px 7px; border-radius: 4px;"
        )
        self.duration_badge.move(190, 114)

        self.main_layout.addWidget(self.thumb_container)

        # Right Side Content Details & Selectors Widget
        self.content_widget = QWidget()
        self.content_widget.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(self.content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(10)

        # Title Label
        self.title_label = QLabel("Media Title")
        self.title_label.setProperty("class", "CardTitle")
        self.title_label.setStyleSheet("font-size: 16px; font-weight: 700; color: #ffffff; line-height: 1.3;")
        self.title_label.setWordWrap(True)
        self.title_label.setMinimumWidth(0)
        content_layout.addWidget(self.title_label)

        # Uploader & Stats Info Row
        self.meta_label = QLabel("👤 Creator  •  ⏱️ 0:00  •  👁️ 0 views")
        self.meta_label.setStyleSheet("color: #a39994; font-size: 12px; font-weight: 500;")
        self.meta_label.setWordWrap(True)
        self.meta_label.setMinimumWidth(0)
        content_layout.addWidget(self.meta_label)

        # Location Input Row
        loc_box = QFrame()
        loc_box.setProperty("class", "LocationBox")
        loc_layout = QHBoxLayout(loc_box)
        loc_layout.setContentsMargins(10, 4, 10, 4)
        loc_layout.setSpacing(10)

        loc_icon = QLabel("📂 Save To:")
        loc_icon.setStyleSheet("color: #a39994; font-size: 12px; font-weight: 600;")
        loc_layout.addWidget(loc_icon)

        self.location_input = QLineEdit()
        self.location_input.setPlaceholderText("Target download path...")
        self.location_input.setStyleSheet("border: none; background: transparent; padding: 2px;")
        self.location_input.setMinimumWidth(0)
        loc_layout.addWidget(self.location_input, stretch=1)

        self.btn_browse_loc = QPushButton("Browse...")
        self.btn_browse_loc.setProperty("class", "BrowseBtn")
        self.btn_browse_loc.setMinimumWidth(75)
        self.btn_browse_loc.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_browse_loc.clicked.connect(self._on_browse_location)
        loc_layout.addWidget(self.btn_browse_loc)

        content_layout.addWidget(loc_box)

        # Action Buttons Row (Responsive Flow Layout for controls)
        action_container = QWidget()
        action_container.setStyleSheet("background: transparent;")
        action_flow = FlowLayout(action_container, margin=0, h_spacing=10, v_spacing=10)

        # Combined Split Download Widget Frame
        self.download_split_frame = QFrame()
        self.download_split_frame.setObjectName("DownloadSplitFrame")
        self.download_split_frame.setStyleSheet("""
            QFrame#DownloadSplitFrame {
                background: #000000;
                border: 2px solid #70c028;
                border-radius: 8px;
            }
        """)
        split_layout = QHBoxLayout(self.download_split_frame)
        split_layout.setContentsMargins(0, 0, 0, 0)
        split_layout.setSpacing(0)

        # Left Side: Green "Download" Action Button
        self.btn_download_now = QPushButton("Download")
        self.btn_download_now.setMinimumWidth(85)
        self.btn_download_now.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_download_now.setStyleSheet("""
            QPushButton {
                background-color: #70c028;
                color: #ffffff;
                font-weight: 800;
                font-size: 13px;
                padding: 10px 18px;
                border: none;
                border-top-left-radius: 6px;
                border-bottom-left-radius: 6px;
                border-top-right-radius: 0px;
                border-bottom-right-radius: 0px;
            }
            QPushButton:hover {
                background-color: #81d234;
            }
        """)
        self.btn_download_now.clicked.connect(self._on_download_now)
        split_layout.addWidget(self.btn_download_now)

        # Right Side: Resolution Dropdown Selector
        self.btn_resolution_select = QPushButton("1080p Full HD  ∨")
        self.btn_resolution_select.setMinimumWidth(110)
        self.btn_resolution_select.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_resolution_select.setStyleSheet("""
            QPushButton {
                background-color: #000000;
                color: #70c028;
                font-weight: 800;
                font-size: 13px;
                padding: 10px 14px;
                border: none;
                border-top-right-radius: 6px;
                border-bottom-right-radius: 6px;
                border-top-left-radius: 0px;
                border-bottom-left-radius: 0px;
            }
            QPushButton:hover {
                background-color: #141414;
                color: #81d234;
            }
            QPushButton::menu-indicator {
                image: none;
            }
        """)

        # Dropdown QMenu for resolution format options
        self.download_qmenu = QMenu(self)
        self.download_qmenu.setStyleSheet("""
            QMenu {
                background-color: #000000;
                border: 2px solid #70c028;
                border-radius: 8px;
                padding: 4px 0px;
            }
            QMenu::item {
                color: #e4dfdc;
                font-weight: 600;
                font-size: 13px;
                padding: 8px 24px;
                margin: 2px 4px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #141414;
                color: #70c028;
                font-weight: 700;
            }
        """)
        self.btn_resolution_select.setMenu(self.download_qmenu)
        split_layout.addWidget(self.btn_resolution_select)

        action_flow.addWidget(self.download_split_frame)

        # Add to Queue Button
        self.btn_add_queue = QPushButton("➕ Add to Queue")
        self.btn_add_queue.setProperty("class", "SecondaryBtn")
        self.btn_add_queue.setMinimumWidth(110)
        self.btn_add_queue.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_add_queue.clicked.connect(self._on_add_to_queue)
        action_flow.addWidget(self.btn_add_queue)

        content_layout.addWidget(action_container)
        self.main_layout.addWidget(self.content_widget, stretch=1)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        w = event.size().width()
        if w < 620 and getattr(self, "is_horizontal_card", True):
            self.main_layout.setDirection(QHBoxLayout.Direction.TopToBottom)
            self.is_horizontal_card = False
        elif w >= 620 and not getattr(self, "is_horizontal_card", True):
            self.main_layout.setDirection(QHBoxLayout.Direction.LeftToRight)
            self.is_horizontal_card = True

    def set_media_info(self, media_info: MediaInfo) -> None:
        self.media_info = media_info
        self.title_label.setText(media_info.title)

        dur_str = format_duration(media_info.duration)
        creator_str = media_info.creator or "Unknown"
        views_str = f"{media_info.view_count:,} views" if getattr(media_info, 'view_count', None) else "Public Media"
        self.meta_label.setText(f"👤 {creator_str}   •   👁️ {views_str}")

        self.duration_badge.setText(dur_str)
        self.duration_badge.raise_()

        # Load Thumbnail
        if media_info.thumbnail_url:
            self._load_thumbnail_async(media_info.thumbnail_url)

        # Dynamically build resolution options from extracted media info
        self._update_quality_pills(media_info)

    def _update_quality_pills(self, media_info: MediaInfo) -> None:
        """Dynamically extract and build resolution options from analyzed YouTube formats."""
        heights = set()
        fps_map: Dict[int, int] = {}
        size_map: Dict[int, int] = {}

        # Extract from structured format models
        for fmt in media_info.formats:
            h = fmt.height
            if not h and fmt.resolution:
                digits = "".join(filter(str.isdigit, fmt.resolution))
                if digits:
                    try:
                        h = int(digits)
                    except ValueError:
                        pass

            if h and 144 <= h <= 4320:
                heights.add(h)
                if fmt.fps:
                    fps_map[h] = max(fps_map.get(h, 0), int(round(fmt.fps)))
                if fmt.filesize:
                    size_map[h] = max(size_map.get(h, 0), fmt.filesize)

        # Extract directly from raw yt-dlp formats
        raw_formats = media_info.raw_info.get("formats") or []
        for r_fmt in raw_formats:
            h = r_fmt.get("height")
            if h and isinstance(h, int) and 144 <= h <= 4320:
                heights.add(h)
                fps = r_fmt.get("fps")
                if fps:
                    fps_map[h] = max(fps_map.get(h, 0), int(round(fps)))
                sz = r_fmt.get("filesize") or r_fmt.get("filesize_approx")
                if sz:
                    size_map[h] = max(size_map.get(h, 0), sz)

        sorted_heights = sorted(list(heights), reverse=True)

        if not sorted_heights:
            sorted_heights = [1080, 720, 480, 360]

        quality_options: List[Tuple[str, str, str, bool]] = []

        top_h = sorted_heights[0]
        top_fps = fps_map.get(top_h, 0)
        fps_str = f" {top_fps}fps" if top_fps >= 50 else ""
        top_name = f"{top_h}p{fps_str}" if top_h < 1440 else (f"4K ({top_h}p)" if top_h >= 2160 else f"2K ({top_h}p)")

        quality_options.append((f"⚡ Best Available ({top_name})", f"{top_h}p", "mp4", False))

        for h in sorted_heights:
            max_fps = fps_map.get(h, 0)
            fps_tag = f" {max_fps}fps" if max_fps >= 50 else ""

            size_str = ""
            if h in size_map and size_map[h] > 0:
                mb = size_map[h] / (1024 * 1024)
                size_str = f" • ~{mb:.0f} MB"

            if h >= 2160:
                label = f"2160p (4K){fps_tag}{size_str}"
            elif h >= 1440:
                label = f"1440p (2K){fps_tag}{size_str}"
            elif h == 1080:
                label = f"1080p (Full HD){fps_tag}{size_str}"
            elif h == 720:
                label = f"720p (HD){fps_tag}{size_str}"
            else:
                label = f"{h}p{fps_tag}{size_str}"

            quality_options.append((label, f"{h}p", "mp4", False))

        quality_options.append(("🎵 Audio Only (MP3 320kbps)", "best", "mp3", True))
        self._pill_configs = quality_options

        # Populate resolution options in QMenu
        self.download_qmenu.clear()

        default_label, default_qual, default_fmt, default_aud = quality_options[0]

        for label_text, qual_val, fmt_val, is_aud in quality_options:
            action = self.download_qmenu.addAction(label_text)
            action.triggered.connect(
                lambda checked=False, q=qual_val, f=fmt_val, a=is_aud, tag=label_text: self._select_format_resolution(q, f, a, tag)
            )

        # Default selection state synchronized with UI button
        self._selected_quality = default_qual
        self._selected_format = default_fmt
        self._is_audio_only = default_aud
        self.btn_resolution_select.setText(f"{default_label}  ∨")

    def _select_format_resolution(self, qual_val: str, fmt_val: str, is_aud: bool, display_tag: str):
        self._selected_quality = qual_val
        self._selected_format = fmt_val
        self._is_audio_only = is_aud
        self.btn_resolution_select.setText(f"{display_tag}  ∨")

    def _load_thumbnail_async(self, url: str) -> None:
        if self._image_thread and self._image_thread.isRunning():
            self._image_thread.terminate()

        self._image_thread = ImageLoaderThread(url, self)
        self._image_thread.image_loaded.connect(self._on_thumbnail_loaded)
        self._image_thread.start()

    def _on_thumbnail_loaded(self, pixmap: QPixmap) -> None:
        self.thumb_label.setPixmap(pixmap)

    def _on_pill_selected(self, btn_id: int):
        if 0 <= btn_id < len(self._pill_configs):
            label_text, qual_val, fmt_val, is_aud = self._pill_configs[btn_id]
            self._selected_quality = qual_val
            self._selected_format = fmt_val
            self._is_audio_only = is_aud

            if is_aud:
                tag = f"{fmt_val.upper()} audio"
            else:
                digits = "".join(filter(str.isdigit, qual_val))
                h_str = digits if digits else "1080"
                tag = f"MP4 {h_str}"

            self.btn_resolution_select.setText(f"{tag}  ∨")

    def _on_browse_location(self):
        d = QFileDialog.getExistingDirectory(self, "Select Save Directory", self.location_input.text())
        if d:
            self.location_input.setText(d)

    def _get_current_options(self) -> DownloadOptions | None:
        if not self.media_info:
            return None

        is_audio = self._is_audio_only or self._selected_format in ["mp3", "m4a", "wav", "flac"]

        return DownloadOptions(
            url=self.media_info.url,
            destination_dir=self.location_input.text().strip(),
            quality=self._selected_quality,
            format=self._selected_format,
            download_type=FormatType.AUDIO if is_audio else FormatType.VIDEO,
            audio_format="mp3" if is_audio else "mp3",
            audio_bitrate="320k",
            download_thumbnail=False,
            embed_subtitles=False,
        )

    def _on_download_now(self):
        opts = self._get_current_options()
        if opts:
            self.start_download.emit(opts)

    def _on_add_to_queue(self):
        opts = self._get_current_options()
        if opts:
            self.add_to_queue.emit(opts)
