"""GUI tests for PySide6 components."""

import pytest
from PySide6.QtWidgets import QApplication
from all_downloader.ui.main_window import MainWindow
from all_downloader.database.db import Base
from all_downloader.database.repository import Repository
from all_downloader.services.settings_service import SettingsService
from all_downloader.services.history_service import HistoryService
from all_downloader.services.statistics_service import StatisticsService
from all_downloader.services.favorite_service import FavoriteService
from all_downloader.core.queue.manager import QueueManager
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@pytest.fixture
def main_window(tmp_path):
    app = QApplication.instance() or QApplication([])

    db_file = tmp_path / "gui_test.db"
    engine = create_engine(f"sqlite:///{db_file}")
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    repo = Repository(session_factory=session_factory)

    settings_service = SettingsService(repo)
    history_service = HistoryService(repo)
    stats_service = StatisticsService(repo)
    fav_service = FavoriteService(repo)
    queue_manager = QueueManager(repository=repo)

    window = MainWindow(
        settings_service=settings_service,
        history_service=history_service,
        stats_service=stats_service,
        favorite_service=fav_service,
        queue_manager=queue_manager,
    )
    return window


def test_main_window_init(main_window):
    assert main_window is not None
    assert main_window.windowTitle().startswith("AS Downloader")
    assert main_window.stacked_widget.count() == len(main_window.nav_bar.NAV_ITEMS)


def test_navigation_pages(main_window):
    # Switch through pages
    for i in range(len(main_window.nav_bar.NAV_ITEMS)):
        main_window.nav_bar.set_active_page(i)
        main_window._on_page_changed(i)
        assert main_window.stacked_widget.currentIndex() == i


def test_favorites_page_interaction(main_window):
    assert hasattr(main_window, "favorites_page")
    main_window._on_add_favorite("Test Channel", "https://youtube.com/@test")
    favs = main_window.favorite_service.get_favorites()
    assert len(favs) == 1
    assert favs[0]["title"] == "Test Channel"

    main_window._on_remove_favorite(favs[0]["id"])
    assert len(main_window.favorite_service.get_favorites()) == 0


def test_media_card_pill_recreation(main_window):
    from all_downloader.core.models import MediaInfo, FormatInfo
    card = main_window.home_page.media_card
    media_info = MediaInfo(
        url="https://youtube.com/watch?v=test",
        title="Test Video",
        formats=[FormatInfo(format_id="137", extension="mp4", resolution="1080p")]
    )
    # Set info twice to ensure clearing existing layout items works cleanly
    card.set_media_info(media_info)
    card.set_media_info(media_info)
    assert len(card.download_qmenu.actions()) > 0


def test_history_button_navigation(main_window):
    # Test top bar history button
    main_window._switch_to_history()
    assert main_window.stacked_widget.currentIndex() == 4

    # Test home page history button signal
    main_window.home_page.view_history_requested.emit()
    assert main_window.stacked_widget.currentIndex() == 4

    # Test downloads page history button signal
    main_window.downloads_page.view_history_requested.emit()
    assert main_window.stacked_widget.currentIndex() == 4


def test_responsive_sidebar_compact_mode(main_window):
    # Test compact mode toggle
    main_window.nav_bar.set_compact_mode(True)
    assert main_window.nav_bar.minimumWidth() == 170

    main_window.nav_bar.set_compact_mode(False)
    assert main_window.nav_bar.minimumWidth() == 230


def test_black_theme_stylesheet():
    from all_downloader.ui.styles import DARK_THEME_QSS
    assert "background-color: #000000;" in DARK_THEME_QSS
    assert "#ContentArea {\n    background-color: #000000;\n}" in DARK_THEME_QSS


def test_completion_notification_sound(main_window, monkeypatch):
    played = []
    monkeypatch.setattr(main_window.notifier, "play_sound", lambda is_error=False: played.append(is_error))

    from all_downloader.core.models import DownloadJobItem, DownloadStatus, DownloadOptions
    opts = DownloadOptions(url="https://youtube.com/watch?v=test", destination_dir=".")
    job = DownloadJobItem(
        id="test-job-1",
        url="https://youtube.com/watch?v=test",
        title="Test Download",
        platform="YouTube",
        creator="Tester",
        options=opts,
        progress_percent=100.0,
        status=DownloadStatus.COMPLETED,
    )
    main_window._on_job_completed(job)
    assert len(played) == 1
    assert played[0] is False


def test_flow_layout():
    from PySide6.QtWidgets import QWidget, QLabel
    from all_downloader.ui.widgets.flow_layout import FlowLayout

    parent = QWidget()
    flow = FlowLayout(parent)
    label1 = QLabel("Chip 1")
    label2 = QLabel("Chip 2")
    flow.addWidget(label1)
    flow.addWidget(label2)

    assert flow.count() == 2
    item0 = flow.itemAt(0)
    assert item0 is not None
    assert item0.widget() == label1
    item1 = flow.itemAt(1)
    assert item1 is not None
    assert item1.widget() == label2


def test_media_card_responsive_direction(main_window):
    from PySide6.QtCore import QSize
    from PySide6.QtGui import QResizeEvent
    from PySide6.QtWidgets import QHBoxLayout

    card = main_window.home_page.media_card
    assert card.is_horizontal_card is True

    # Simulate resize to narrow width
    narrow_event = QResizeEvent(QSize(500, 600), QSize(1000, 600))
    card.resizeEvent(narrow_event)
    assert card.is_horizontal_card is False
    assert card.main_layout.direction() == QHBoxLayout.Direction.TopToBottom

    # Simulate resize to wide width
    wide_event = QResizeEvent(QSize(900, 600), QSize(500, 600))
    card.resizeEvent(wide_event)
    assert card.is_horizontal_card is True
    assert card.main_layout.direction() == QHBoxLayout.Direction.LeftToRight





