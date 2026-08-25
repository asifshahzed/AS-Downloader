# Changelog

All notable changes to **AS Downloader** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-08-25

### Added
- **Production Automatic Update System**: GitHub Releases API integration supporting Stable and Beta channels with semantic versioning.
- **Background Update Checker**: Non-blocking asynchronous update checks on startup and manual triggers from Settings.
- **Custom Dark Theme Update Dialogs**: `UpdateAvailableDialog`, `UpdateProgressDialog`, and `AboutDialog` styled matching `DARK_THEME_QSS`.
- **Standalone Updater Process**: External updater with automatic backups, SHA-256 verification, failure rollback, and restart logic.
- **Full-Resolution YouTube Extraction**: Restored 720p, 1080p, 1440p (2K), 2160p (4K), and 60fps format detection and DASH stream merging via FFmpeg.
- **Resolution Verification**: Post-download output verification with `ffprobe` to ensure downloaded video width and height match requested quality.
- **Settings & About Tab**: Dedicated Settings controls for update frequency, release channel, GitHub repository configuration, and version information.
