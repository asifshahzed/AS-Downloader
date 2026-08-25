"""Unit tests for automatic update service, version comparison, and schedule helper logic."""

import pytest
from datetime import datetime, timedelta
from all_downloader.services.update_service import UpdateService, UpdateReleaseInfo, UpdateAssetInfo
from all_downloader.app.constants import APP_VERSION


def test_version_comparison():
    assert UpdateService.compare_versions("1.0.0", "1.0.1") == -1
    assert UpdateService.compare_versions("1.0.10", "1.0.9") == 1
    assert UpdateService.compare_versions("1.1.0", "1.0.99") == 1
    assert UpdateService.compare_versions("2.0.0", "1.9.9") == 1
    assert UpdateService.compare_versions("1.0.0", "1.0.0") == 0


def test_update_schedule_due_check():
    now_iso = datetime.now().isoformat()
    yesterday_iso = (datetime.now() - timedelta(days=2)).isoformat()
    last_week_iso = (datetime.now() - timedelta(days=8)).isoformat()

    assert UpdateService.is_due_for_check("", "Daily") is True
    assert UpdateService.is_due_for_check(now_iso, "Daily") is False
    assert UpdateService.is_due_for_check(yesterday_iso, "Daily") is True
    assert UpdateService.is_due_for_check(now_iso, "Weekly") is False
    assert UpdateService.is_due_for_check(last_week_iso, "Weekly") is True
    assert UpdateService.is_due_for_check(yesterday_iso, "Never") is False


def test_update_release_info_model():
    asset = UpdateAssetInfo(name="ASDownloader-1.0.1-Setup.exe", download_url="https://github.com/example/test.exe", size=500000)
    rel = UpdateReleaseInfo(
        version="1.0.1",
        name="AS Downloader v1.0.1",
        body="## What's New\n- Fixes and updates",
        published_at="2026-08-25",
        html_url="https://github.com/example/releases/tag/v1.0.1",
        matched_asset=asset,
        sha256_checksum="a" * 64
    )
    assert rel.version == "1.0.1"
    assert rel.matched_asset is not None
    assert rel.matched_asset.name == "ASDownloader-1.0.1-Setup.exe"
    assert rel.sha256_checksum is not None
    assert len(rel.sha256_checksum) == 64
