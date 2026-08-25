"""Queue and Batch Manager Page View."""

from typing import List
from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QFileDialog,
    QSpinBox,
    QFrame,
    QMessageBox,
)


class QueuePage(QWidget):
    """Batch URL Queue Manager Page."""

    batch_start_requested = Signal(list)  # list of url strings

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Title
        title_box = QVBoxLayout()
        title = QLabel("Queue & Batch Downloader")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #f8fafc;")
        subtitle = QLabel("Paste multiple links or import TXT/CSV files for batch queuing.")
        subtitle.setStyleSheet("font-size: 14px; color: #94a3b8;")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        layout.addLayout(title_box)

        # Batch Text Area & Controls
        batch_card = QFrame()
        batch_card.setProperty("class", "CardWidget")
        card_layout = QVBoxLayout(batch_card)
        card_layout.setSpacing(12)

        card_layout.addWidget(QLabel("Paste URLs (one per line):"))
        self.text_area = QTextEdit()
        self.text_area.setPlaceholderText("https://www.youtube.com/watch?v=...\nhttps://www.tiktok.com/@user/video/...\nhttps://instagram.com/reel/...")
        self.text_area.setMaximumHeight(140)
        card_layout.addWidget(self.text_area)

        btn_row = QHBoxLayout()
        self.btn_import = QPushButton("📁 Import TXT / CSV File")
        self.btn_import.setProperty("class", "SecondaryBtn")
        self.btn_import.clicked.connect(self._on_import_file)
        btn_row.addWidget(self.btn_import)

        btn_row.addStretch()

        self.btn_queue = QPushButton("⚡ Add All to Queue")
        self.btn_queue.setProperty("class", "PrimaryBtn")
        self.btn_queue.clicked.connect(self._on_add_to_queue)
        btn_row.addWidget(self.btn_queue)

        card_layout.addLayout(btn_row)
        layout.addWidget(batch_card)

        # Queue Table Header & Controls
        queue_header = QHBoxLayout()
        queue_header.addWidget(QLabel("Current Queue"))
        queue_header.addStretch()

        queue_header.addWidget(QLabel("Max Concurrency:"))
        self.concurrency_spin = QSpinBox()
        self.concurrency_spin.setRange(1, 10)
        self.concurrency_spin.setValue(3)
        queue_header.addWidget(self.concurrency_spin)

        layout.addLayout(queue_header)

        # Queue Table
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Title / URL", "Platform", "Status", "Progress"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(self.table)

    def _on_import_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Import URLs File", "", "Text & CSV Files (*.txt *.csv);;All Files (*)")
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    lines = [line.strip() for line in f if line.strip()]
                    self.text_area.setPlainText("\n".join(lines))
            except Exception as err:
                QMessageBox.critical(self, "Import Error", f"Could not read file:\n{err}")

    def _on_add_to_queue(self):
        content = self.text_area.toPlainText().strip()
        if not content:
            QMessageBox.warning(self, "Input Required", "Please paste or import at least one URL.")
            return

        urls = [line.strip() for line in content.splitlines() if line.strip().startswith("http")]
        if not urls:
            QMessageBox.warning(self, "Invalid Input", "No valid HTTP/HTTPS URLs were found.")
            return

        self.text_area.clear()
        self.batch_start_requested.emit(urls)
