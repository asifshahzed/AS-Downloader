import sys
from PySide6.QtWidgets import QSystemTrayIcon, QApplication
from PySide6.QtGui import QIcon
from loguru import logger

if sys.platform == "win32":
    try:
        import winsound
    except ImportError:
        winsound = None
else:
    winsound = None


class NotificationService:
    """Desktop notification service using Qt System Tray Icon and Sound Effects."""

    def __init__(self, tray_icon: QSystemTrayIcon | None = None):
        self.tray_icon = tray_icon

    def play_sound(self, is_error: bool = False) -> None:
        """Play notification completion sound."""
        try:
            if sys.platform == "win32" and winsound:
                if is_error:
                    winsound.MessageBeep(winsound.MB_ICONHAND)
                else:
                    # Windows notification sound or chime
                    winsound.PlaySound("SystemNotification", winsound.SND_ALIAS | winsound.SND_ASYNC)
            else:
                QApplication.beep()
        except Exception as err:
            logger.warning(f"Could not play notification sound: {err}")

    def notify(self, title: str, message: str, is_error: bool = False, play_audio: bool = True) -> None:
        """Show system desktop toast notification and play sound."""
        logger.info(f"Notification: [{title}] {message}")
        if play_audio:
            self.play_sound(is_error=is_error)
        if self.tray_icon and self.tray_icon.isSystemTrayAvailable():
            icon_type = QSystemTrayIcon.MessageIcon.Critical if is_error else QSystemTrayIcon.MessageIcon.Information
            self.tray_icon.showMessage(title, message, icon_type, 4000)

