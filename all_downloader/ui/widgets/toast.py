"""Floating notification toast widget matching reference design."""

from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QPoint
from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QFrame, QGraphicsDropShadowEffect


class ToastWidget(QFrame):
    """Bottom-right floating notification toast matching reference UI."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ToastCard")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.SubWindow)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 12, 16, 12)
        layout.setSpacing(12)

        # Checkmark Circle Icon
        icon_label = QLabel("✔")
        icon_label.setObjectName("ToastIcon")
        icon_label.setStyleSheet("""
            background-color: #0d3b36;
            color: #14b8a6;
            border: 1px solid #14b8a6;
            border-radius: 14px;
            min-width: 28px;
            max-width: 28px;
            min-height: 28px;
            max-height: 28px;
            font-size: 14px;
            font-weight: bold;
        """)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)

        # Text Details
        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)

        self.title_label = QLabel("Link Analyzed")
        self.title_label.setObjectName("ToastTitle")
        text_layout.addWidget(self.title_label)

        self.sub_label = QLabel("Media title here...")
        self.sub_label.setObjectName("ToastSub")
        self.sub_label.setWordWrap(True)
        self.sub_label.setMaximumWidth(340)
        text_layout.addWidget(self.sub_label)

        layout.addLayout(text_layout)

        # Hide timer
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.hide)

        self.hide()

    def show_toast(self, title: str, message: str, duration_ms: int = 5000):
        self.title_label.setText(title)
        self.sub_label.setText(message)
        self.adjustSize()

        parent = self.parent()
        if isinstance(parent, QWidget):
            p_rect = parent.rect()
            x = p_rect.width() - self.width() - 24
            y = p_rect.height() - self.height() - 24
            self.move(x, y)

        self.raise_()
        self.show()
        self._timer.start(duration_ms)
