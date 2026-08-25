"""GitHub Release update service and non-blocking worker threads for AS Downloader."""

import os
import re
import sys
import json
import time
import hashlib
import tempfile
import requests
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Tuple
from packaging.version import parse as parse_version, Version
from pydantic import BaseModel, Field
from PySide6.QtCore import QThread, Signal
from loguru import logger

from all_downloader.app.constants import APP_VERSION, DEFAULT_GITHUB_OWNER, DEFAULT_GITHUB_REPO


def get_updater_logger():
    """Ensure dedicated logs/updater.log file exists and returns logger instance."""
    log_dir = Path.home() / ".as_downloader" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    updater_log_file = log_dir / "updater.log"
    return updater_log_file


def log_updater_event(message: str, level: str = "INFO"):
    """Write sanitized update events to dedicated logs/updater.log."""
    try:
        log_file = get_updater_logger()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"[{timestamp}] [{level}] {message}\n"
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(entry)
    except Exception:
        pass


class UpdateAssetInfo(BaseModel):
    name: str
    download_url: str
    size: int = 0
    sha256_hash: Optional[str] = None


class UpdateReleaseInfo(BaseModel):
    version: str
    name: str
    body: str
    published_at: str
    is_prerelease: bool = False
    html_url: str
    assets: List[UpdateAssetInfo] = Field(default_factory=list)
    matched_asset: Optional[UpdateAssetInfo] = None
    sha256_checksum: Optional[str] = None
    is_mandatory: bool = False


class UpdateCheckerWorker(QThread):
    """Background worker thread for querying GitHub Releases API without blocking UI."""
    update_checked = Signal(object, str)  # (UpdateReleaseInfo | None, error_message)

    def __init__(
        self,
        owner: str = DEFAULT_GITHUB_OWNER,
        repo: str = DEFAULT_GITHUB_REPO,
        channel: str = "Stable",
        parent=None,
    ):
        super().__init__(parent)
        self.owner = owner
        self.repo = repo
        self.channel = channel.lower()

    def run(self):
        try:
            log_updater_event(f"Starting update check against GitHub: {self.owner}/{self.repo} (Channel: {self.channel})")
            url = f"https://api.github.com/repos/{self.owner}/{self.repo}/releases"
            
            headers = {
                "Accept": "application/vnd.github+json",
                "User-Agent": "ASDownloader-Updater/1.0",
            }

            resp = requests.get(url, headers=headers, timeout=10)
            if resp.status_code != 200:
                err = f"GitHub API HTTP error {resp.status_code}"
                log_updater_event(err, level="WARNING")
                self.update_checked.emit(None, err)
                return

            releases_data = resp.json()
            if not isinstance(releases_data, list) or not releases_data:
                self.update_checked.emit(None, "No releases found on GitHub repository.")
                return

            candidate_release = None

            for rel in releases_data:
                if rel.get("draft"):
                    continue

                is_pre = bool(rel.get("prerelease"))
                if self.channel == "stable" and is_pre:
                    continue

                tag_name = rel.get("tag_name", "").lstrip("vV").strip()
                if not tag_name:
                    continue

                candidate_release = rel
                break

            if not candidate_release:
                self.update_checked.emit(None, "No compatible releases found.")
                return

            rel_version_str = candidate_release.get("tag_name", "").lstrip("vV").strip()
            
            # Robust version comparison
            current_v = parse_version(APP_VERSION)
            latest_v = parse_version(rel_version_str)

            if latest_v <= current_v:
                log_updater_event(f"App is up to date (Current: {APP_VERSION}, Latest: {rel_version_str})")
                self.update_checked.emit(None, "")
                return

            # Extract assets
            raw_assets = candidate_release.get("assets", [])
            asset_objs: List[UpdateAssetInfo] = []
            matched_asset: Optional[UpdateAssetInfo] = None

            for a in raw_assets:
                aname = a.get("name", "")
                d_url = a.get("browser_download_url", "")
                size = a.get("size", 0)
                asset_item = UpdateAssetInfo(name=aname, download_url=d_url, size=size)
                asset_objs.append(asset_item)

                # Asset selection logic for Windows
                aname_lower = aname.lower()
                if aname_lower.endswith(".exe") or aname_lower.endswith(".zip"):
                    if "asdownloader" in aname_lower or "setup" in aname_lower:
                        matched_asset = asset_item

            if not matched_asset and asset_objs:
                for a_item in asset_objs:
                    if a_item.name.lower().endswith(".exe") or a_item.name.lower().endswith(".zip"):
                        matched_asset = a_item
                        break

            body_text = candidate_release.get("body", "") or "This update contains stability improvements and bug fixes."
            
            # Parse SHA256 checksum from release notes body or assets if present
            sha256_found = None
            sha_match = re.search(r"sha256[:\s=]+([a-fA-F0-9]{64})", body_text, re.IGNORECASE)
            if sha_match:
                sha256_found = sha_match.group(1).lower()

            is_mandatory = "mandatory: true" in body_text.lower() or "critical update" in body_text.lower()

            rel_info = UpdateReleaseInfo(
                version=rel_version_str,
                name=candidate_release.get("name") or f"AS Downloader v{rel_version_str}",
                body=body_text,
                published_at=candidate_release.get("published_at", "")[:10],
                is_prerelease=bool(candidate_release.get("prerelease")),
                html_url=candidate_release.get("html_url", ""),
                assets=asset_objs,
                matched_asset=matched_asset,
                sha256_checksum=sha256_found,
                is_mandatory=is_mandatory,
            )

            log_updater_event(f"New update found! Version: {rel_version_str}, Asset: {matched_asset.name if matched_asset else 'None'}")
            self.update_checked.emit(rel_info, "")

        except Exception as ex:
            err_msg = f"Update check failed: {str(ex)}"
            log_updater_event(err_msg, level="WARNING")
            self.update_checked.emit(None, err_msg)


class UpdateDownloaderWorker(QThread):
    """Asynchronous worker for downloading release asset with progress, ETA, speed, and SHA256 validation."""
    progress_updated = Signal(dict)
    download_finished = Signal(str)  # returns local path of downloaded asset
    download_failed = Signal(str)

    def __init__(self, download_url: str, expected_sha256: Optional[str] = None, parent=None):
        super().__init__(parent)
        self.download_url = download_url
        self.expected_sha256 = expected_sha256
        self._is_cancelled = False

    def cancel(self):
        self._is_cancelled = True

    def run(self):
        try:
            filename = os.path.basename(self.download_url) or "ASDownloader-Update.exe"
            update_dir = Path(tempfile.gettempdir()) / "ASDownloader" / "updates"
            update_dir.mkdir(parents=True, exist_ok=True)
            target_path = update_dir / filename

            log_updater_event(f"Downloading update asset from {self.download_url} to {target_path}")

            headers = {"User-Agent": "ASDownloader-Updater/1.0"}
            response = requests.get(self.download_url, headers=headers, stream=True, timeout=15)
            response.raise_for_status()

            total_length = int(response.headers.get("content-length", 0))
            downloaded = 0
            start_time = time.time()
            sha256_hasher = hashlib.sha256()

            with open(target_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=65536):
                    if self._is_cancelled:
                        f.close()
                        if target_path.exists():
                            target_path.unlink()
                        log_updater_event("Download cancelled by user.")
                        self.download_failed.emit("Update download cancelled by user.")
                        return

                    if chunk:
                        f.write(chunk)
                        sha256_hasher.update(chunk)
                        downloaded += len(chunk)
                        
                        elapsed = time.time() - start_time
                        speed = downloaded / elapsed if elapsed > 0 else 0.0
                        eta = (total_length - downloaded) / speed if speed > 0 and total_length > 0 else 0
                        percent = (downloaded / total_length * 100.0) if total_length > 0 else 0.0

                        self.progress_updated.emit({
                            "downloaded": downloaded,
                            "total": total_length,
                            "percent": round(percent, 1),
                            "speed_bytes_sec": speed,
                            "eta_seconds": int(eta),
                        })

            calculated_hash = sha256_hasher.hexdigest().lower()
            log_updater_event(f"Download complete. SHA256: {calculated_hash}")

            if self.expected_sha256:
                if calculated_hash != self.expected_sha256.lower():
                    if target_path.exists():
                        target_path.unlink()
                    err = "SHA256 checksum mismatch. Downloaded file may be corrupted."
                    log_updater_event(err, level="ERROR")
                    self.download_failed.emit(err)
                    return

            self.download_finished.emit(str(target_path))

        except Exception as e:
            err = f"Download failed: {str(e)}"
            log_updater_event(err, level="ERROR")
            self.download_failed.emit(err)


class UpdateService:
    """Core manager service coordinating update checks, scheduling, and launching updaters."""

    def __init__(self, owner: str = DEFAULT_GITHUB_OWNER, repo: str = DEFAULT_GITHUB_REPO):
        self.owner = owner
        self.repo = repo

    @staticmethod
    def is_due_for_check(last_check_iso: str, frequency: str) -> bool:
        """Determine if background update check is due based on schedule frequency."""
        freq_lower = (frequency or "").lower()
        if "never" in freq_lower:
            return False
        if "startup" in freq_lower or not last_check_iso:
            return True

        try:
            last_dt = datetime.fromisoformat(last_check_iso)
            if last_dt.tzinfo is not None:
                last_dt = last_dt.replace(tzinfo=None)
            now = datetime.now()

            if "day" in freq_lower or "daily" in freq_lower:
                return (now - last_dt) >= timedelta(days=1)
            elif "week" in freq_lower or "weekly" in freq_lower:
                return (now - last_dt) >= timedelta(days=7)
        except Exception:
            return True

        return True

    @staticmethod
    def compare_versions(v1: str, v2: str) -> int:
        """Compare two version strings using packaging.version (-1 if v1 < v2, 0 if v1 == v2, 1 if v1 > v2)."""
        p1 = parse_version(v1)
        p2 = parse_version(v2)
        if p1 < p2:
            return -1
        elif p1 > p2:
            return 1
        return 0
