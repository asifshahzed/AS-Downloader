"""Statistics Dashboard Page View."""

from typing import Dict, Any
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
)
from all_downloader.utils.formatting import format_bytes


class StatCard(QFrame):
    """Card widget displaying a single metric."""

    def __init__(self, title: str, value: str, icon: str = "📊", parent=None):
        super().__init__(parent)
        self.setProperty("class", "CardWidget")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)

        header = QHBoxLayout()
        header.addWidget(QLabel(f"{icon} {title}"))
        layout.addLayout(header)

        self.val_label = QLabel(value)
        self.val_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #38bdf8; margin-top: 8px;")
        layout.addWidget(self.val_label)

    def set_value(self, val: str):
        self.val_label.setText(val)


class StatisticsPage(QWidget):
    """Statistics Dashboard Page."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        # Header
        title_box = QVBoxLayout()
        title = QLabel("Statistics & Performance")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #f8fafc;")
        subtitle = QLabel("Overview of total downloads, data throughput, and platform distribution.")
        subtitle.setStyleSheet("font-size: 14px; color: #94a3b8;")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        layout.addLayout(title_box)

        # Metric Cards Row
        cards_row = QHBoxLayout()
        cards_row.setSpacing(16)

        self.card_total = StatCard("Total Downloads", "0", "📦")
        self.card_success = StatCard("Successful", "0", "✅")
        self.card_failed = StatCard("Failed", "0", "❌")
        self.card_data = StatCard("Total Data", "0 B", "💾")
        self.card_rate = StatCard("Success Rate", "0.0%", "🎯")

        cards_row.addWidget(self.card_total)
        cards_row.addWidget(self.card_success)
        cards_row.addWidget(self.card_failed)
        cards_row.addWidget(self.card_data)
        cards_row.addWidget(self.card_rate)

        layout.addLayout(cards_row)

        # Breakdown Table Header
        layout.addWidget(QLabel("<b>Downloads by Platform</b>"))

        self.platform_table = QTableWidget(0, 2)
        self.platform_table.setHorizontalHeaderLabels(["Platform", "Count"])
        self.platform_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.platform_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(self.platform_table)

    def set_statistics_data(self, data: Dict[str, Any]):
        self.card_total.set_value(str(data.get("total_downloads", 0)))
        self.card_success.set_value(str(data.get("successful", 0)))
        self.card_failed.set_value(str(data.get("failed", 0)))
        self.card_data.set_value(format_bytes(data.get("total_bytes", 0)))

        rate = data.get("success_rate", 0.0)
        self.card_rate.set_value(f"{rate:.1f}%")

        by_platform: Dict[str, int] = data.get("by_platform", {})
        self.platform_table.setRowCount(len(by_platform))
        for row, (plat, cnt) in enumerate(by_platform.items()):
            self.platform_table.setItem(row, 0, QTableWidgetItem(plat))
            self.platform_table.setItem(row, 1, QTableWidgetItem(str(cnt)))
