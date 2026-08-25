"""Application main entry point with exception handling hook."""

import sys
import traceback
from pathlib import Path

# Ensure project root is in sys.path when script is executed directly
project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtGui import QIcon
from loguru import logger
from all_downloader.app.bootstrap import bootstrap_application
from all_downloader.app.constants import APP_NAME, ORGANIZATION_NAME, ORGANIZATION_DOMAIN
from all_downloader.ui.styles import DARK_THEME_QSS
from all_downloader.ui.main_window import MainWindow


def handle_uncaught_exception(exctype, value, tb):
    """Global exception handler to catch unhandled errors gracefully."""
    err_msg = "".join(traceback.format_exception(exctype, value, tb))
    logger.error(f"Uncaught Exception:\n{err_msg}")
    
    app = QApplication.instance()
    if app:
        QMessageBox.critical(
            None,
            "Application Error",
            f"An unexpected error occurred:\n\n{str(value)}\n\nPlease check logs for details.",
        )


def main():
    """Main application launcher."""
    sys.excepthook = handle_uncaught_exception

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(ORGANIZATION_NAME)
    app.setOrganizationDomain(ORGANIZATION_DOMAIN)
    app.setStyleSheet(DARK_THEME_QSS)

    # Global App Icon (Logo 1)
    icon_path = Path(__file__).resolve().parent.parent / "resources" / "as_downloader_app_icon.ico"
    if not icon_path.exists():
        icon_path = Path(__file__).resolve().parent.parent / "resources" / "as_downloader_app_icon.png"
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))

    # Bootstrap services
    services = bootstrap_application()

    window = MainWindow(
        settings_service=services["settings_service"],
        history_service=services["history_service"],
        stats_service=services["stats_service"],
        favorite_service=services["favorite_service"],
        queue_manager=services["queue_manager"],
    )
    window.show()

    # Recover unfinished queue jobs if any
    unfinished = services["queue_manager"].load_persisted_queue()
    if unfinished:
        window.status_bar.showMessage(f"Loaded {len(unfinished)} pending queue downloads from database.")

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
