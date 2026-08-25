"""Duplicate media detector using URL normalization, Media ID, and filename checks."""

import hashlib
from pathlib import Path
from typing import Optional, List, Dict, Any
from urllib.parse import urlparse, parse_qs, urlunparse
from all_downloader.database.repository import Repository


class DuplicateDetector:
    """Detect duplicate media prior to or during downloads."""

    def __init__(self, repository: Optional[Repository] = None):
        self.repo = repository or Repository()

    @staticmethod
    def normalize_url(url: str) -> str:
        """Strip tracking parameters to get normalized canonical URL."""
        parsed = urlparse(url.strip())
        # Filter tracking query parameters like utm_*, feature, si
        qd = parse_qs(parsed.query)
        cleaned_qs = {k: v for k, v in qd.items() if not k.startswith("utm_") and k not in ["si", "fbclid"]}
        query_str = "&".join(f"{k}={v[0]}" for k, v in cleaned_qs.items())
        return urlunparse((parsed.scheme, parsed.netloc, parsed.path, parsed.params, query_str, parsed.fragment))

    def is_duplicate_url(self, url: str) -> Optional[Dict[str, Any]]:
        """Check history for duplicate URL."""
        norm = self.normalize_url(url)
        history = self.repo.get_history()
        for item in history:
            if self.normalize_url(item["url"]) == norm:
                return item
        return None

    @staticmethod
    def compute_file_hash(file_path: Path, chunk_size: int = 65536) -> Optional[str]:
        """Compute SHA256 hash of a local file."""
        if not file_path.is_file():
            return None
        hasher = hashlib.sha256()
        try:
            with open(file_path, "rb") as f:
                while chunk := f.read(chunk_size):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except Exception:
            return None
