"""URL validation and platform detection utilities."""

import re
from urllib.parse import urlparse

# URL validation regex matching HTTP/HTTPS URLs
URL_REGEX = re.compile(
    r"^https?://"  # http:// or https://
    r"(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|"  # domain...
    r"localhost|"  # localhost...
    r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})"  # ...or ip
    r"(?::\d+)?"  # optional port
    r"(?:/?|[/?]\S+)$",
    re.IGNORECASE,
)

PLATFORM_PATTERNS = {
    "YouTube": [r"youtube\.com", r"youtu\.be"],
    "Instagram": [r"instagram\.com", r"instagr\.am"],
    "TikTok": [r"tiktok\.com"],
    "Facebook": [r"facebook\.com", r"fb\.watch", r"fb\.gg"],
    "Twitter/X": [r"twitter\.com", r"x\.com"],
    "Reddit": [r"reddit\.com", r"redd\.it"],
    "Pinterest": [r"pinterest\.com", r"pin\.it"],
    "Vimeo": [r"vimeo\.com"],
    "Twitch": [r"twitch\.tv"],
    "SoundCloud": [r"soundcloud\.com"],
    "Dailymotion": [r"dailymotion\.com", r"dai\.ly"],
    "LinkedIn": [r"linkedin\.com"],
    "Snapchat": [r"snapchat\.com"],
    "Threads": [r"threads\.net"],
    "Rumble": [r"rumble\.com"],
}


def is_valid_url(url: str) -> bool:
    """Validate if the string is a properly formatted HTTP/HTTPS URL."""
    if not url or not isinstance(url, str):
        return False
    url = url.strip()
    if not (url.startswith("http://") or url.startswith("https://")):
        return False
    return bool(URL_REGEX.match(url))


def detect_platform(url: str) -> str:
    """Detect platform name based on URL pattern or return 'Other'."""
    if not is_valid_url(url):
        return "Unknown"
    
    domain = urlparse(url).netloc.lower()
    for platform, patterns in PLATFORM_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, domain, re.IGNORECASE) or re.search(pattern, url, re.IGNORECASE):
                return platform
    return "Other"
