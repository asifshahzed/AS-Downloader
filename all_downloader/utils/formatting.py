"""Formatting utilities for sizes, duration, speeds, and dates."""

from datetime import datetime


def format_bytes(size: int | float | None) -> str:
    """Format bytes into human readable binary format (KB, MB, GB)."""
    if size is None or size < 0:
        return "Unknown"
    
    size = float(size)
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} PB"


def format_speed(bytes_per_sec: float | None) -> str:
    """Format download speed into human readable string."""
    if bytes_per_sec is None or bytes_per_sec <= 0:
        return "0 B/s"
    return f"{format_bytes(bytes_per_sec)}/s"


def format_duration(seconds: int | float | None) -> str:
    """Format duration in seconds into HH:MM:SS or MM:SS."""
    if seconds is None or seconds < 0:
        return "--:--"
    
    total = int(seconds)
    hours = total // 3600
    minutes = (total % 3600) // 60
    secs = total % 60
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def format_eta(seconds: int | float | None) -> str:
    """Format estimated time remaining."""
    if seconds is None or seconds < 0:
        return "--:--"
    return format_duration(seconds)


def format_date(dt: datetime | None) -> str:
    """Format datetime into readable standard string."""
    if not dt:
        return ""
    return dt.strftime("%Y-%m-%d %H:%M:%S")
