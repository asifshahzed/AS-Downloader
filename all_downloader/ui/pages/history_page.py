"""Download History Page View."""

import os
from typing import List, Dict, Any, Optional
from PySide6.QtCore import Signal, Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QApplication,
    QFrame,
    QScrollArea,
)
from all_downloader.utils.formatting import format_bytes, format_date


class HistoryPage(QWidget):
    """Download History Page."""

    clear_history_requested = Signal()
    redownload_requested = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.history_items: List[Dict[str, Any]] = []
        self._init_ui()

    def _init_ui(self):
        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setStyleSheet("background: transparent;")
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        content_widget = QWidget()
        content_widget.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(content_widget)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)

        # Title Header
        title = QLabel("Download History")
        title.setStyleSheet("font-size: 26px; font-weight: 800; color: #ffffff;")
        layout.addWidget(title)

        # History Table
        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(["Title", "Platform", "Quality", "Format", "Size", "Downloaded At", "Actions"])
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(44)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setShowGrid(True)

        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #000000;
                border: 1px solid #1f1f1f;
                border-radius: 12px;
                gridline-color: #1f1f1f;
                color: #e4dfdc;
                font-size: 13px;
                outline: 0;
            }
            QTableWidget::item {
                padding: 8px 12px;
                border-bottom: 1px solid #1a1a1a;
            }
            QTableWidget::item:selected {
                background-color: #1a1410;
                color: #70c028;
                font-weight: 600;
            }
            QHeaderView::section {
                background-color: #000000;
                color: #70c028;
                font-weight: 800;
                font-size: 13px;
                border: none;
                border-bottom: 2px solid #70c028;
                padding: 10px 12px;
                text-align: left;
            }
        """)

        header = self.table.horizontalHeader()
        header.setMinimumSectionSize(90)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(self.table)
        scroll_area.setWidget(content_widget)
        page_layout.addWidget(scroll_area)

    def set_history_items(self, items: List[Dict[str, Any]]) -> None:
        self.history_items = items
        self._render_history()

    def _render_history(self):
        self.table.setRowCount(len(self.history_items))
        for row, item in enumerate(self.history_items):
            self.table.setItem(row, 0, QTableWidgetItem(item.get("title", "Untitled")))
            self.table.setItem(row, 1, QTableWidgetItem(item.get("platform", "Other")))
            self.table.setItem(row, 2, QTableWidgetItem(item.get("quality", "-")))
            self.table.setItem(row, 3, QTableWidgetItem(item.get("format", "-")))
            self.table.setItem(row, 4, QTableWidgetItem(format_bytes(item.get("file_size", 0))))
            self.table.setItem(row, 5, QTableWidgetItem(format_date(item.get("downloaded_at"))))

            # Action Buttons Layout (Folder & Copy Link)
            action_widget = QWidget()
            action_widget.setStyleSheet("background: transparent;")
            act_layout = QHBoxLayout(action_widget)
            act_layout.setContentsMargins(6, 4, 6, 4)
            act_layout.setSpacing(8)

            btn_folder = QPushButton("📂 Folder")
            btn_folder.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_folder.setToolTip("Open containing folder")
            btn_folder.setStyleSheet("""
                QPushButton {
                    background-color: #000000;
                    color: #70c028;
                    font-size: 11px;
                    font-weight: 700;
                    padding: 5px 10px;
                    border-radius: 6px;
                    border: 1px solid #70c028;
                }
                QPushButton:hover {
                    background-color: #70c028;
                    color: #ffffff;
                }
            """)
            btn_folder.clicked.connect(lambda _, path=item.get("file_path"): self._open_folder(path))
            act_layout.addWidget(btn_folder)

            btn_copy = QPushButton("📋 Link")
            btn_copy.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_copy.setToolTip("Copy URL to clipboard")
            btn_copy.setStyleSheet("""
                QPushButton {
                    background-color: #000000;
                    color: #e4dfdc;
                    font-size: 11px;
                    font-weight: 700;
                    padding: 5px 10px;
                    border-radius: 6px;
                    border: 1px solid #333333;
                }
                QPushButton:hover {
                    background-color: #141414;
                    color: #70c028;
                    border-color: #70c028;
                }
            """)
            btn_copy.clicked.connect(lambda _, url=item.get("url"): QApplication.clipboard().setText(url if isinstance(url, str) else ""))
            act_layout.addWidget(btn_copy)

            self.table.setCellWidget(row, 6, action_widget)

    def _open_folder(self, file_path: Optional[str] = None):
        if file_path and os.path.exists(file_path):
            folder = os.path.dirname(file_path)
            QDesktopServices.openUrl(QUrl.fromLocalFile(folder))
        elif file_path:
            folder = os.path.dirname(file_path)
            if os.path.exists(folder):
                QDesktopServices.openUrl(QUrl.fromLocalFile(folder))
