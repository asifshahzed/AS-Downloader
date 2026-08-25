"""Bootstrap application resources, logging, database, and services."""

import sys
from all_downloader.utils.logging import setup_logging
from all_downloader.database.db import init_db
from all_downloader.database.repository import Repository
from all_downloader.services.settings_service import SettingsService
from all_downloader.services.history_service import HistoryService
from all_downloader.services.statistics_service import StatisticsService
from all_downloader.services.favorite_service import FavoriteService
from all_downloader.core.queue.manager import QueueManager


def bootstrap_application():
    """Perform early application bootstrap tasks."""
    setup_logging()
    init_db()

    repo = Repository()
    settings_service = SettingsService(repo)
    history_service = HistoryService(repo)
    stats_service = StatisticsService(repo)
    favorite_service = FavoriteService(repo)

    settings = settings_service.get_settings()
    queue_manager = QueueManager(
        repository=repo,
        history_service=history_service,
        statistics_service=stats_service,
        max_concurrent=settings.max_concurrent_downloads,
    )

    return {
        "settings_service": settings_service,
        "history_service": history_service,
        "stats_service": stats_service,
        "favorite_service": favorite_service,
        "queue_manager": queue_manager,
    }
