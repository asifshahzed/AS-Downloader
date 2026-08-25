"""Structured logging configuration for ALL DOWNLOADER."""

import sys
from loguru import logger
from all_downloader.utils.paths import get_logs_dir

_LOGGING_INITIALIZED = False


def setup_logging(log_level: str = "INFO") -> None:
    """Initialize structured application logging with console output and log files."""
    global _LOGGING_INITIALIZED
    if _LOGGING_INITIALIZED:
        return

    log_dir = get_logs_dir()
    log_file = log_dir / "all_downloader.log"

    logger.remove()

    # Console sink
    logger.add(
        sys.stdout,
        level=log_level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level:7}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        colorize=True,
    )

    # File sink (rotating daily or 10 MB, retention 7 days)
    logger.add(
        log_file,
        level=log_level,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level:7} | {name}:{function}:{line} - {message}",
        rotation="10 MB",
        retention="7 days",
        encoding="utf-8",
        backtrace=True,
        diagnose=True,
    )

    _LOGGING_INITIALIZED = True
    logger.info(f"Logging initialized. Level: {log_level}, Log file: {log_file}")
