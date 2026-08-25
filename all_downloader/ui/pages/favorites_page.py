"""Favorites Page View."""

from typing import List, Dict, Any
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
)


class FavoritesPage(QWidget):
    """Favorites Page for saved URLs, channels, and presets."""

    add_favorite_requested = Signal(str, str)  # title, url
    remove_favorite_requested = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title_box = QVBoxLayout()
        title = QLabel("Favorites & Saved Channels")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #f8fafc;")
        subtitle = QLabel("Save your favorite creators, channels, and playlist links for quick access.")
        subtitle.setStyleSheet("font-size: 14px; color: #94a3b8;")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        layout.addLayout(title_box)

        # Quick Add Row
        add_row = QHBoxLayout()
        self.input_title = QLineEdit()
        self.input_title.setPlaceholderText("Favorite Name (e.g. Favorite Music Channel)")
        add_row.addWidget(self.input_title)

        self.input_url = QLineEdit()
        self.input_url.setPlaceholderText("URL link...")
        add_row.addWidget(self.input_url, stretch=1)

        self.btn_add = QPushButton("⭐ Add Favorite")
        self.btn_add.setProperty("class", "PrimaryBtn")
        self.btn_add.clicked.connect(self._on_add)
        add_row.addWidget(self.btn_add)

        layout.addLayout(add_row)

        # Favorites Table
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Name", "URL", "Platform", "Actions"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(self.table)

    def set_favorites(self, items: List[Dict[str, Any]]):
        self.table.setRowCount(len(items))
        for row, item in enumerate(items):
            self.table.setItem(row, 0, QTableWidgetItem(item.get("title", "")))
            self.table.setItem(row, 1, QTableWidgetItem(item.get("url", "")))
            self.table.setItem(row, 2, QTableWidgetItem(item.get("platform", "Other")))

            btn_del = QPushButton("❌ Remove")
            btn_del.setProperty("class", "DangerBtn")
            fav_id = item.get("id")
            btn_del.clicked.connect(lambda _, fid=fav_id: self.remove_favorite_requested.emit(fid))
            self.table.setCellWidget(row, 3, btn_del)

    def _on_add(self):
        t = self.input_title.text().strip()
        u = self.input_url.text().strip()
        if not t or not u:
            QMessageBox.warning(self, "Input Required", "Please fill in both Name and URL.")
            return
        self.input_title.clear()
        self.input_url.clear()
        self.add_favorite_requested.emit(t, u)
