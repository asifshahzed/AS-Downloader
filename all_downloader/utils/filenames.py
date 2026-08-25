"""Filename sanitization and path traversal prevention utilities."""

import os
import re
from pathlib import Path

# Windows reserved names
RESERVED_NAMES = {
    "CON", "PRN", "AUX", "NUL",
    "COM1", "COM2", "COM3", "COM4", "COM5", "COM6", "COM7", "COM8", "COM9",
    "LPT1", "LPT2", "LPT3", "LPT4", "LPT5", "LPT6", "LPT7", "LPT8", "LPT9"
}

# Illegal characters in Windows filenames
ILLEGAL_CHARS_REGEX = re.compile(r'[\\/:*?"<>|]')


def sanitize_filename(filename: str, max_length: int = 200, replacement: str = "_") -> str:
    """Sanitize filename to prevent invalid characters, path traversal, or reserved words."""
    if not filename:
        return "unnamed_media"
    
    # Strip whitespace and leading/trailing dots/slashes
    filename = filename.strip().strip(". ")
    
    # Replace illegal characters
    cleaned = ILLEGAL_CHARS_REGEX.sub(replacement, filename)
    
    # Remove control characters
    cleaned = "".join(ch for ch in cleaned if ord(ch) >= 32)
    
    # Split stem and suffix if applicable
    parts = cleaned.rsplit(".", 1)
    stem = parts[0]
    ext = f".{parts[1]}" if len(parts) > 1 else ""
    
    # Check reserved Windows filenames
    if stem.upper() in RESERVED_NAMES:
        stem = f"{stem}_file"
        
    # Enforce maximum length
    max_stem_len = max(1, max_length - len(ext))
    stem = stem[:max_stem_len].strip().strip(". ")
    
    final_name = f"{stem}{ext}" if stem else "unnamed_media"
    return final_name


def ensure_within_directory(target_path: Path, base_dir: Path) -> bool:
    """Verify target_path remains inside base_dir to prevent path traversal."""
    try:
        resolved_target = target_path.resolve()
        resolved_base = base_dir.resolve()
        return resolved_base in resolved_target.parents or resolved_base == resolved_target
    except Exception:
        return False
