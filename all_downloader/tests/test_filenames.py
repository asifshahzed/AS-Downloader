"""Unit tests for filename sanitization and path traversal prevention."""

from pathlib import Path
from all_downloader.utils.filenames import sanitize_filename, ensure_within_directory


def test_sanitize_filename():
    assert sanitize_filename("Normal Video Title.mp4") == "Normal Video Title.mp4"
    # Illegal Windows characters
    assert sanitize_filename("Video: <Title> | Part 1?.mp4") == "Video_ _Title_ _ Part 1_.mp4"
    # Windows reserved names
    assert sanitize_filename("CON.mp4") == "CON_file.mp4"
    assert sanitize_filename("NUL.txt") == "NUL_file.txt"
    # Length limit
    long_name = "A" * 300 + ".mp4"
    sanitized = sanitize_filename(long_name, max_length=50)
    assert len(sanitized) <= 50
    assert sanitized.endswith(".mp4")


def test_ensure_within_directory():
    base = Path("/downloads/app").resolve()
    inside = base / "YouTube" / "video.mp4"
    outside = base / ".." / ".." / "system32" / "cmd.exe"
    
    assert ensure_within_directory(inside, base) is True
    assert ensure_within_directory(outside, base) is False
