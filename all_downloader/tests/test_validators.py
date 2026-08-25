"""Unit tests for URL validators and platform detection."""

import pytest
from all_downloader.utils.validators import is_valid_url, detect_platform


def test_is_valid_url():
    assert is_valid_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ") is True
    assert is_valid_url("http://tiktok.com/@user/video/123456") is True
    assert is_valid_url("https://instagram.com/reel/C12345") is True
    assert is_valid_url("ftp://invalid-scheme.com") is False
    assert is_valid_url("not_a_url") is False
    assert is_valid_url("") is False
    assert is_valid_url(None) is False


def test_detect_platform():
    assert detect_platform("https://www.youtube.com/watch?v=123") == "YouTube"
    assert detect_platform("https://youtu.be/123") == "YouTube"
    assert detect_platform("https://www.instagram.com/reel/123") == "Instagram"
    assert detect_platform("https://www.tiktok.com/@user/video/123") == "TikTok"
    assert detect_platform("https://x.com/user/status/123") == "Twitter/X"
    assert detect_platform("https://unknown-domain.org/video") == "Other"
