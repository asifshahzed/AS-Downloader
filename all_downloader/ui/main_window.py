"""Main Application Window styled to match reference design."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QStackedWidget,
    QStatusBar,
    QSystemTrayIcon,
    QMessageBox,
    QFileDialog,
    QLabel,
    QPushButton,
)
from PySide6.QtGui import QIcon

from datetime import datetime
import os
import sys
import subprocess
from pathlib import Path
from PySide6.QtGui import QIcon

from all_downloader.app.constants import APP_VERSION
from all_downloader.ui.styles import DARK_THEME_QSS
from all_downloader.ui.widgets.nav_bar import NavBar
from all_downloader.ui.widgets.toast import ToastWidget
from all_downloader.ui.pages.home_page import HomePage
from all_downloader.ui.pages.downloads_page import DownloadsPage
from all_downloader.ui.pages.queue_page import QueuePage
from all_downloader.ui.pages.history_page import HistoryPage
from all_downloader.ui.pages.favorites_page import FavoritesPage
from all_downloader.ui.pages.tools_page import ToolsPage
from all_downloader.ui.pages.settings_page import SettingsPage
from all_downloader.ui.dialogs.update_dialog import UpdateAvailableDialog, UpdateProgressDialog, AboutDialog

from all_downloader.core.models import DownloadOptions, AppSettingsModel, MediaInfo, DownloadJobItem
from all_downloader.core.queue.manager import QueueManager
from all_downloader.core.clipboard.monitor import ClipboardMonitor
from all_downloader.core.notifications.notifier import NotificationService
from all_downloader.services.settings_service import SettingsService
from all_downloader.services.history_service import HistoryService
from all_downloader.services.statistics_service import StatisticsService
from all_downloader.services.favorite_service import FavoriteService
from all_downloader.services.update_service import UpdateService, UpdateCheckerWorker, UpdateDownloaderWorker, UpdateReleaseInfo, log_updater_event
from all_downloader.workers.analyzer_worker import AnalyzerWorker
from all_downloader.workers.conversion_worker import ConversionWorker
from all_downloader.workers.batch_worker import BatchWorker


class MainWindow(QMainWindow):
    """Main window container for AS Downloader Studio Pro application."""

    def __init__(
        self,
        settings_service: SettingsService,
        history_service: HistoryService,
        stats_service: StatisticsService,
        favorite_service: FavoriteService,
        queue_manager: QueueManager,
        parent=None,
    ):
        super().__init__(parent)
        self.settings_service = settings_service
        self.history_service = history_service
        self.stats_service = stats_service
        self.favorite_service = favorite_service
        self.queue_manager = queue_manager

        self.setWindowTitle("AS Downloader Studio Pro")
        self.resize(1200, 800)
        self.setMinimumSize(960, 640)

        # Application Icon (Logo 1)
        icon_path = Path(__file__).resolve().parent.parent / "resources" / "as_downloader_app_icon.ico"
        if not icon_path.exists():
            icon_path = Path(__file__).resolve().parent.parent / "resources" / "as_downloader_app_icon.png"

        self.tray_icon = QSystemTrayIcon(self)
        if icon_path.exists():
            app_icon = QIcon(str(icon_path))
            self.setWindowIcon(app_icon)
            self.tray_icon.setIcon(app_icon)

        self.notifier = NotificationService(self.tray_icon)
        self.clipboard_monitor = ClipboardMonitor(self)

        self._active_analyzer: AnalyzerWorker | None = None
        self._active_conversion: ConversionWorker | None = None
        self._active_batch: BatchWorker | None = None

        self._update_checker_worker: UpdateCheckerWorker | None = None
        self._update_downloader_worker: UpdateDownloaderWorker | None = None
        self._progress_dialog: UpdateProgressDialog | None = None

        self._init_ui()
        self._wire_signals()
        self.setStyleSheet(DARK_THEME_QSS)

        # First launch banner & background update check
        self._check_first_launch_update_banner()
        self._check_startup_updates()

    def _init_ui(self):
        central_widget = QWidget()
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar Navigation
        self.nav_bar = NavBar()
        main_layout.addWidget(self.nav_bar)

        # Main Workspace Layout (Top bar + Content)
        right_container = QWidget()
        right_layout = QVBoxLayout(right_container)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        # Top Bar
        top_bar = QWidget()
        top_bar.setObjectName("HeaderTopBar")
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(24, 12, 24, 8)
        top_layout.setSpacing(16)

        top_layout.addStretch()

        # Top Right Badges & Controls
        self.btn_top_history = QPushButton("📜 Download History")
        self.btn_top_history.setProperty("class", "HeaderSettingsBtn")
        self.btn_top_history.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_top_history.clicked.connect(self._switch_to_history)
        top_layout.addWidget(self.btn_top_history)

        local_badge = QLabel("⚡ 100% Local Render")
        local_badge.setObjectName("TopBadgeLocal")
        top_layout.addWidget(local_badge)

        right_layout.addWidget(top_bar)

        # Content Area Stacked Widget
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setObjectName("ContentArea")

        # Pages
        self.home_page = HomePage()
        self.queue_page = QueuePage()
        self.tools_page = ToolsPage()
        self.downloads_page = DownloadsPage()
        self.history_page = HistoryPage()
        self.favorites_page = FavoritesPage()
        self.settings_page = SettingsPage()

        self.stacked_widget.addWidget(self.home_page)       # Index 0: Quick Download
        self.stacked_widget.addWidget(self.queue_page)      # Index 1: Bulk URLs
        self.stacked_widget.addWidget(self.tools_page)      # Index 2: Channel / Playlist
        self.stacked_widget.addWidget(self.downloads_page)  # Index 3: Active Queue
        self.stacked_widget.addWidget(self.history_page)    # Index 4: Media Library
        self.stacked_widget.addWidget(self.settings_page)   # Index 5: Settings & Cookies

        right_layout.addWidget(self.stacked_widget, stretch=1)
        main_layout.addWidget(right_container, stretch=1)

        self.setCentralWidget(central_widget)

        # Toast Notification Widget
        self.toast = ToastWidget(central_widget)

        # Status Bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage(f"AS Downloader v{APP_VERSION}")

    def _wire_signals(self):
        # Nav Page Change
        self.nav_bar.page_changed.connect(self._on_page_changed)

        # Home Page Signals
        self.home_page.analyze_url_requested.connect(self._start_url_analysis)
        self.home_page.start_download_requested.connect(self._start_download_job)
        self.home_page.view_history_requested.connect(self._switch_to_history)

        # Queue Manager Signals
        self.queue_manager.job_added.connect(self.downloads_page.update_or_add_job)
        self.queue_manager.job_updated.connect(self.downloads_page.update_or_add_job)
        self.queue_manager.job_completed.connect(self._on_job_completed)
        self.queue_manager.job_failed.connect(self._on_job_failed)

        # Downloads Page Control Signals
        self.downloads_page.pause_job_requested.connect(self.queue_manager.pause_job)
        self.downloads_page.resume_job_requested.connect(self.queue_manager.resume_job)
        self.downloads_page.cancel_job_requested.connect(self.queue_manager.cancel_job)
        self.downloads_page.retry_job_requested.connect(self.queue_manager.retry_job)

        self.downloads_page.pause_all_requested.connect(self.queue_manager.pause_all)
        self.downloads_page.resume_all_requested.connect(self.queue_manager.resume_all)
        self.downloads_page.cancel_all_requested.connect(self.queue_manager.cancel_all)
        self.downloads_page.view_history_requested.connect(self._switch_to_history)

        # Queue Page Batch Signals
        self.queue_page.batch_start_requested.connect(self._start_batch_analysis)

        # History Page Signals
        self.history_page.clear_history_requested.connect(self._on_clear_history)

        # Tools Page Signals
        self.tools_page.run_tool_requested.connect(self._start_tool_execution)

        # Settings Page Signals
        self.settings_page.settings_saved.connect(self._on_settings_saved)
        self.settings_page.check_updates_now_requested.connect(self._on_manual_check_updates)

        # Clipboard Monitor
        self.clipboard_monitor.url_detected.connect(self._on_clipboard_url_detected)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        w = event.size().width()
        # Responsive breakpoint: adapt nav sidebar compact mode below 920px
        if hasattr(self, 'nav_bar'):
            self.nav_bar.set_compact_mode(w < 920)

        central_widget = self.centralWidget()
        if central_widget and hasattr(self, 'toast') and self.toast.isVisible():
            p_rect = central_widget.rect()
            x = p_rect.width() - self.toast.width() - 24
            y = p_rect.height() - self.toast.height() - 24
            self.toast.move(x, y)

    def _switch_to_history(self):
        """Navigate cleanly to Download History page."""
        self.nav_bar.set_active_page(4)
        self.stacked_widget.setCurrentIndex(4)
        self.history_page.set_history_items(self.history_service.get_history())

    def _on_page_changed(self, index: int):
        self.stacked_widget.setCurrentIndex(index)
        if index == 4:  # History / Media Library
            self.history_page.set_history_items(self.history_service.get_history())

    def _start_url_analysis(self, url: str):
        if self._active_analyzer and self._active_analyzer.isRunning():
            self._active_analyzer.cancel()
            self._active_analyzer.wait(2000)

        self.status_bar.showMessage(f"Analyzing URL: {url}...")
        self._active_analyzer = AnalyzerWorker(url, parent=self)

        def _on_analyzed(info: MediaInfo):
            self.home_page.display_media_info(info)
            if not self.home_page.media_card.location_input.text():
                self.home_page.media_card.location_input.setText(self.settings_service.get_settings().default_download_dir)
            self.status_bar.showMessage("Link Analyzed Successfully")
            # Show floating toast matching reference screenshot
            self.toast.show_toast("Link Analyzed", info.title)

        self._active_analyzer.analysis_completed.connect(_on_analyzed)
        self._active_analyzer.analysis_failed.connect(self.home_page.display_error)
        self._active_analyzer.start()

    def _start_download_job(self, options: DownloadOptions, title: str, platform: str, creator: str):
        settings = self.settings_service.get_settings()
        dest_dir = options.destination_dir or settings.default_download_dir

        if not dest_dir:
            selected_dir = QFileDialog.getExistingDirectory(
                self,
                f"Select Download Directory for '{title}'",
                "",
            )
            if not selected_dir:
                self.status_bar.showMessage("Download cancelled: No location selected.")
                return
            dest_dir = selected_dir

        options.destination_dir = dest_dir

        job = self.queue_manager.add_job(options=options, title=title, platform=platform, creator=creator)
        self.status_bar.showMessage(f"Queued download: {title}")
        self.notifier.notify("Download Started", f"Queued '{title}'", play_audio=False)
        self.nav_bar.set_active_page(3)  # Switch to Active Queue (Downloads)
        self.stacked_widget.setCurrentIndex(3)

    def _on_job_completed(self, job: DownloadJobItem):
        self.status_bar.showMessage(f"Completed download: {job.title}")
        # System Tray + Sound Notification
        self.notifier.notify("Download Completed", f"Successfully downloaded '{job.title}'", is_error=False, play_audio=True)
        # On-screen Toast notification
        if hasattr(self, 'toast'):
            self.toast.show_toast("Download Completed", job.title)

    def _on_job_failed(self, job: DownloadJobItem, error_msg: str):
        self.status_bar.showMessage(f"Download failed: {job.title}")
        self.notifier.notify("Download Failed", f"Failed to download '{job.title}': {error_msg}", is_error=True, play_audio=True)

    def _start_batch_analysis(self, urls: list):
        self.status_bar.showMessage(f"Analyzing batch of {len(urls)} URLs...")
        self._active_batch = BatchWorker(urls)

        def _on_batch_media(media_info: MediaInfo):
            settings = self.settings_service.get_settings()
            opts = DownloadOptions(
                url=media_info.url,
                destination_dir=settings.default_download_dir,
                quality=settings.default_quality,
                format=settings.default_format,
            )
            self.queue_manager.add_job(options=opts, title=media_info.title, platform=media_info.platform, creator=media_info.creator or "Unknown")

        self._active_batch.media_analyzed.connect(_on_batch_media)
        self._active_batch.batch_finished.connect(lambda s, f: QMessageBox.information(self, "Batch Complete", f"Queued {s} URLs successfully. (Failed: {f})"))
        self._active_batch.start()
        self.nav_bar.set_active_page(3)  # Switch to Active Queue
        self.stacked_widget.setCurrentIndex(3)

    def _start_tool_execution(self, task_type: str, input_file: str, output_file: str, start_time: str, end_time: str):
        self.status_bar.showMessage("Running FFmpeg media processing tool...")
        self._active_conversion = ConversionWorker(
            task_type=task_type,
            input_file=input_file,
            output_file=output_file,
            start_time=start_time,
            end_time=end_time,
        )
        self._active_conversion.conversion_completed.connect(
            lambda res: QMessageBox.information(self, "Tool Execution Finished", f"Output file created successfully:\n{res}")
        )
        self._active_conversion.conversion_failed.connect(
            lambda err: QMessageBox.critical(self, "Tool Execution Failed", f"FFmpeg processing failed:\n{err}")
        )
        self._active_conversion.start()

    def _on_clear_history(self):
        self.history_service.clear_all()
        self.history_page.set_history_items([])

    def _on_add_favorite(self, title: str, url: str):
        self.favorite_service.add_favorite(title, url, "Other")
        if hasattr(self, "favorites_page"):
            self.favorites_page.set_favorites(self.favorite_service.get_favorites())

    def _on_remove_favorite(self, fav_id: int):
        self.favorite_service.remove_favorite(fav_id)
        if hasattr(self, "favorites_page"):
            self.favorites_page.set_favorites(self.favorite_service.get_favorites())

    def _on_settings_saved(self, settings: AppSettingsModel):
        self.settings_service.save_settings(settings)

    def _on_clipboard_url_detected(self, url: str):
        reply = QMessageBox.question(
            self,
            "Public Media URL Detected",
            f"Clipboard monitor detected a public media link:\n\n{url}\n\nWould you like to analyze this URL now?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.nav_bar.set_active_page(0)
            self.stacked_widget.setCurrentIndex(0)
            self.home_page.url_input.setText(url)
            self._start_url_analysis(url)

    # --- AUTOMATIC UPDATER SYSTEM HANDLERS ---
    def _check_first_launch_update_banner(self):
        """Notify user if application was recently updated to a new version."""
        settings = self.settings_service.get_settings()
        if settings.last_installed_version_notified != APP_VERSION:
            settings.last_installed_version_notified = APP_VERSION
            self.settings_service.save_settings(settings)
            log_updater_event(f"Application launched under version {APP_VERSION}")

    def _check_startup_updates(self):
        """Launch background update check if enabled and due."""
        settings = self.settings_service.get_settings()
        if settings.auto_check_updates and UpdateService.is_due_for_check(settings.last_update_check_iso, settings.update_frequency):
            self._launch_update_check(is_manual=False)

    def _on_manual_check_updates(self):
        """Manual check trigger from Settings or About screen."""
        self._launch_update_check(is_manual=True)

    def _launch_update_check(self, is_manual: bool = False):
        """Start non-blocking UpdateCheckerWorker thread."""
        settings = self.settings_service.get_settings()
        if self._update_checker_worker and self._update_checker_worker.isRunning():
            return

        if is_manual:
            self.status_bar.showMessage("Checking GitHub Releases for updates...")
            if hasattr(self, 'toast'):
                self.toast.show_toast("Update Check", "Querying GitHub Releases for new version...")

        self._update_checker_worker = UpdateCheckerWorker(
            owner=settings.github_owner,
            repo=settings.github_repo,
            channel=settings.update_channel,
            parent=self,
        )
        self._update_checker_worker.update_checked.connect(
            lambda rel, err: self._on_update_checked(rel, err, is_manual)
        )

        settings.last_update_check_iso = datetime.now().isoformat()
        self.settings_service.save_settings(settings)
        self._update_checker_worker.start()

    def _on_update_checked(self, release_info: UpdateReleaseInfo | None, error_msg: str, is_manual: bool):
        if error_msg:
            if is_manual:
                QMessageBox.warning(self, "Update Check Failed", f"Could not query GitHub for updates:\n\n{error_msg}")
            self.status_bar.showMessage(f"Update check failed: {error_msg}")
            return

        if release_info:
            settings = self.settings_service.get_settings()
            if release_info.version == settings.skipped_version and not is_manual and not release_info.is_mandatory:
                log_updater_event(f"Skipping notification for skipped version {release_info.version}")
                return

            dialog = UpdateAvailableDialog(release_info, self)
            dialog.update_now_signal.connect(lambda: self._start_update_download(release_info))
            dialog.skip_version_signal.connect(self._on_skip_version)
            dialog.exec()
        elif is_manual:
            QMessageBox.information(
                self,
                "AS Downloader is Up to Date",
                f"You are running the latest version of AS Downloader (v{APP_VERSION})."
            )
            self.status_bar.showMessage("AS Downloader is up to date.")

    def _on_skip_version(self, version: str):
        settings = self.settings_service.get_settings()
        settings.skipped_version = version
        self.settings_service.save_settings(settings)
        if hasattr(self, 'toast'):
            self.toast.show_toast("Version Skipped", f"Version {version} will be skipped.")

    def _start_update_download(self, release_info: UpdateReleaseInfo):
        if not release_info.matched_asset:
            QMessageBox.warning(self, "No Compatible Asset", "No compatible Windows update asset was found in the GitHub release.")
            return

        # Active downloads safety check
        active_jobs = [j for j in self.queue_manager.jobs if j.status in ["DOWNLOADING", "ANALYZING", "PROCESSING", "MERGING"]]
        if active_jobs:
            reply = QMessageBox.question(
                self,
                "Active Downloads Running",
                f"There are currently {len(active_jobs)} active download(s) running in the queue.\n\n"
                "Updating now will close AS Downloader and restart after installation.\n\n"
                "Are you sure you want to proceed with the update now?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if reply == QMessageBox.StandardButton.No:
                return

        self._progress_dialog = UpdateProgressDialog(release_info.version, self)
        self._update_downloader_worker = UpdateDownloaderWorker(
            download_url=release_info.matched_asset.download_url,
            expected_sha256=release_info.sha256_checksum,
            parent=self,
        )

        self._update_downloader_worker.progress_updated.connect(self._progress_dialog.update_progress)
        self._update_downloader_worker.download_finished.connect(
            lambda target_file: self._on_update_download_finished(target_file, release_info.version)
        )
        self._update_downloader_worker.download_failed.connect(self._on_update_download_failed)
        self._progress_dialog.cancelled_signal.connect(self._update_downloader_worker.cancel)

        self._update_downloader_worker.start()
        self._progress_dialog.exec()

    def _on_update_download_failed(self, err_msg: str):
        if self._progress_dialog:
            self._progress_dialog.reject()
        QMessageBox.critical(self, "Update Download Failed", f"Could not download update:\n\n{err_msg}")

    def _on_update_download_finished(self, downloaded_file: str, version: str):
        if self._progress_dialog:
            self._progress_dialog.accept()

        log_updater_event(f"Update download completed. Spawning standalone updater for package '{downloaded_file}'")

        # Locate updater script / entry point
        updater_script = Path(__file__).resolve().parent.parent / "updater" / "standalone_updater.py"
        app_dir = Path(__file__).resolve().parent.parent.parent
        target_exe = sys.executable if getattr(sys, "frozen", False) else str(app_dir / "main.py")

        cmd = [
            sys.executable,
            str(updater_script),
            "--pid", str(os.getpid()),
            "--update-file", downloaded_file,
            "--app-dir", str(app_dir),
            "--target-exe", str(target_exe),
            "--version", version,
        ]

        try:
            subprocess.Popen(cmd)
            self.close()
            from PySide6.QtWidgets import QApplication
            QApplication.quit()
        except Exception as ex:
            log_updater_event(f"Failed to launch standalone updater: {ex}", level="ERROR")
            QMessageBox.critical(self, "Updater Launch Error", f"Could not launch updater process:\n{ex}")

