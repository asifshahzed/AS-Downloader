"""Media Tools Page View."""

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QComboBox,
    QFileDialog,
    QFrame,
    QMessageBox,
)


class ToolsPage(QWidget):
    """Media Processing Toolbox Page."""

    run_tool_requested = Signal(str, str, str, str, str)  # task_type, input_file, output_file, start_time, end_time

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        # Header
        title_box = QVBoxLayout()
        title = QLabel("Media Toolbox")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #f8fafc;")
        subtitle = QLabel("Process local video & audio files: Trim or Convert formats using FFmpeg.")
        subtitle.setStyleSheet("font-size: 14px; color: #94a3b8;")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        layout.addLayout(title_box)

        # Tool 1: Format Converter
        conv_card = QFrame()
        conv_card.setProperty("class", "CardWidget")
        c_layout = QVBoxLayout(conv_card)
        c_layout.addWidget(QLabel("<b>1. Media Format Converter & Audio Extractor</b>"))

        r1 = QHBoxLayout()
        self.conv_input = QLineEdit()
        self.conv_input.setPlaceholderText("Select video or audio file...")
        r1.addWidget(self.conv_input, stretch=1)

        btn_browse1 = QPushButton("📂 Browse...")
        btn_browse1.setProperty("class", "BrowseBtn")
        btn_browse1.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_browse1.clicked.connect(lambda: self._browse_file(self.conv_input))
        r1.addWidget(btn_browse1)
        c_layout.addLayout(r1)

        r2 = QHBoxLayout()
        r2.addWidget(QLabel("Convert to:"))
        self.conv_format = QComboBox()
        self.conv_format.addItems(["MP4", "MKV", "WebM", "MP3", "M4A", "WAV", "FLAC"])
        r2.addWidget(self.conv_format)

        btn_run_conv = QPushButton("⚡ Convert Format")
        btn_run_conv.setProperty("class", "PrimaryBtn")
        btn_run_conv.clicked.connect(self._on_run_convert)
        r2.addWidget(btn_run_conv)
        r2.addStretch()
        c_layout.addLayout(r2)

        layout.addWidget(conv_card)

        # Tool 2: Video Trimmer
        trim_card = QFrame()
        trim_card.setProperty("class", "CardWidget")
        t_layout = QVBoxLayout(trim_card)
        t_layout.addWidget(QLabel("<b>2. Video / Audio Trimmer</b>"))

        r3 = QHBoxLayout()
        self.trim_input = QLineEdit()
        self.trim_input.setPlaceholderText("Select media file to trim...")
        r3.addWidget(self.trim_input, stretch=1)

        btn_browse2 = QPushButton("📂 Browse...")
        btn_browse2.setProperty("class", "BrowseBtn")
        btn_browse2.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_browse2.clicked.connect(lambda: self._browse_file(self.trim_input))
        r3.addWidget(btn_browse2)
        t_layout.addLayout(r3)

        r4 = QHBoxLayout()
        r4.addWidget(QLabel("Start Time (HH:MM:SS):"))
        self.trim_start = QLineEdit("00:00:00")
        self.trim_start.setMaximumWidth(100)
        r4.addWidget(self.trim_start)

        r4.addWidget(QLabel("End Time (HH:MM:SS):"))
        self.trim_end = QLineEdit("00:01:00")
        self.trim_end.setMaximumWidth(100)
        r4.addWidget(self.trim_end)

        btn_run_trim = QPushButton("✂️ Trim File")
        btn_run_trim.setProperty("class", "PrimaryBtn")
        btn_run_trim.clicked.connect(self._on_run_trim)
        r4.addWidget(btn_run_trim)
        r4.addStretch()
        t_layout.addLayout(r4)

        layout.addWidget(trim_card)
        layout.addStretch()

    def _browse_file(self, line_edit: QLineEdit):
        path, _ = QFileDialog.getOpenFileName(self, "Select Media File", "", "Media Files (*.mp4 *.mkv *.webm *.avi *.mov *.mp3 *.m4a *.wav);;All Files (*)")
        if path:
            line_edit.setText(path)

    def _on_run_convert(self):
        inp = self.conv_input.text().strip()
        if not inp:
            QMessageBox.warning(self, "File Required", "Please select an input media file.")
            return
        ext = self.conv_format.currentText().lower()
        out_file, _ = QFileDialog.getSaveFileName(self, "Save Converted File", f"converted_output.{ext}", f"Target Format (*.{ext})")
        if out_file:
            self.run_tool_requested.emit("convert", inp, out_file, "", "")

    def _on_run_trim(self):
        inp = self.trim_input.text().strip()
        if not inp:
            QMessageBox.warning(self, "File Required", "Please select a media file to trim.")
            return
        start_t = self.trim_start.text().strip()
        end_t = self.trim_end.text().strip()
        out_file, _ = QFileDialog.getSaveFileName(self, "Save Trimmed File", "trimmed_media.mp4", "Video Files (*.mp4 *.mkv)")
        if out_file:
            self.run_tool_requested.emit("trim", inp, out_file, start_t, end_t)

