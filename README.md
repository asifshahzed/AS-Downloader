# AS DOWNLOADER

A professional, production-quality multi-platform desktop media downloader and manager for Windows, macOS, and Linux. Built with Python 3.12, PySide6 (Qt 6), SQLite, yt-dlp, and FFmpeg.

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/PySide6-6.6+-green.svg)](https://pypi.org/project/PySide6/)
[![Build](https://img.shields.io/badge/build-PyInstaller-orange.svg)](https://pyinstaller.org/)

---

## Features

- **⚡ Smart Download**: Single-click URL analysis, format inspection, and intelligent resolution selection.
- **Multithreaded Qt Workers**: Non-blocking background worker threads for URL analysis, video downloading, and FFmpeg conversion.
- **Format & Quality Selection**: Full resolution choices up to 4K/2K/1080p/720p, container selection (MP4, WebM, MKV), and high-quality audio extraction (MP3, M4A, WAV, FLAC).
- **Subtitles & Thumbnails**: Automatic caption detection, multi-language VTT/SRT subtitles, and HD thumbnail previews.
- **Batch Processing & Persistent Queue**: Queue multiple links, import links from TXT/CSV files, configure concurrency, pause/resume downloads, and recover queue state automatically across app restarts.
- **Media Processing Toolbox**: Built-in FFmpeg utility tools for video trimming, format conversion, single frame JPEG extraction, and time-interval frame extraction.
- **Clipboard URL Monitoring**: Smart clipboard listener that automatically detects media links.
- **Download History & Statistics**: Searchable SQLite download history, duplicate detection, and interactive visual statistics dashboard.
- **Automatic Updates**: Integrated update checker and one-click downloader via GitHub Releases.

---

## Supported Platforms

AS Downloader supports downloading public media from popular platforms powered by `yt-dlp`:

- **YouTube** (Videos, Shorts, Playlists, Channels)
- **TikTok** (Videos, Photo Slides)
- **Instagram** (Reels, Posts)
- **Facebook** (Public Videos & Watch)
- **Twitter / X** (Video Posts)
- **Reddit** (Media Posts)
- **Pinterest** (Video Pins)
- **Vimeo** (Public Videos)
- **SoundCloud** (Audio Tracks)
- Generic public web media streams

> **Compliance Notice**: AS Downloader strictly respects platform terms of service, copyright rules, and public media access controls. It **does not** bypass private content restrictions, paywalls, DRM, or authentication mechanisms.

---

## Requirements

- **Operating System**: Windows 10/11, macOS 11+, or modern Linux distribution
- **Python**: Python 3.12 or higher
- **FFmpeg**: Required for audio extraction, video merging, and media processing tools

---

## Installation & Development Setup

### 1. Clone the Repository

```bash
git clone https://github.com/asifshahzed/AS-Downloader.git
cd AS-Downloader
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Running the Application

To launch AS Downloader directly from source:

```bash
python main.py
```

or via the module entry point:

```bash
python -m all_downloader.app.main
```

---

## Building the Windows Application

AS Downloader can be compiled into a standalone Windows executable using PyInstaller:

```bash
pyinstaller AllDownloader.spec
```

The compiled binary will be placed inside `dist/AllDownloader/AllDownloader.exe`.

---

## FFmpeg Setup

FFmpeg is essential for combining audio/video streams and converting media formats.

1. **Automatic Detection**: Place `ffmpeg.exe` and `ffprobe.exe` inside your system `PATH` or inside the `resources/` folder.
2. **Manual Configuration**: Navigate to **Settings -> FFmpeg Configuration** in AS Downloader to specify a custom executable path.

---

## Configuration

Application settings are managed through the built-in Settings UI and persisted via `platformdirs`:

- **Download Directory**: Default download location for single and batch items.
- **Concurrent Downloads**: Set maximum parallel download slots (1–5).
- **Update Frequency**: Configure update check schedule (Startup, Daily, Weekly, Never).
- **Theme**: Dark/Light mode customization with modern Qt styling.

---

## Auto-Update System & GitHub Releases

AS Downloader includes a built-in automatic update checker that queries the public GitHub Releases API:

- **Repository Target**: `asifshahzed/AS-Downloader`
- **Release Assets**: The updater fetches release metadata, checks SHA-256 binary checksums, and prompts the user when a new release package is available.
- **Release Verification**: Checksums are validated before executing standalone updater updates.

---

## Project Structure

```text
AS-Downloader/
├── all_downloader/
│   ├── app/           # App initialization, main entry point, global constants
│   ├── core/          # Pydantic models, data structures, app configuration
│   ├── database/      # SQLite database engine, ORM models, repository layer
│   ├── platforms/     # Platform adapters & yt-dlp extractor interfaces
│   ├── resources/     # Application icons, logos, and static assets
│   ├── services/      # History, favorites, statistics, settings, update services
│   ├── tests/         # Pytest unit and GUI test suite
│   ├── ui/            # PySide6 main window, pages, custom widgets, dialogs, styles
│   ├── updater/       # Standalone binary update installer helper
│   ├── utils/         # FFmpeg helpers, filename sanitization, paths, loguru logger
│   └── workers/       # QThread background workers for non-blocking UI
├── resources/         # Icons, application logo assets
├── AllDownloader.spec # PyInstaller spec configuration
├── main.py            # Root launcher script
├── pyproject.toml     # Setuptools package & tool configurations
├── requirements.txt   # Runtime & dev dependencies
├── README.md          # Project documentation
└── .gitignore         # Git exclusion rules
```

---

## Troubleshooting

- **`FFmpeg not found`**: Download FFmpeg binaries from [ffmpeg.org](https://ffmpeg.org/download.html) and add `ffmpeg.exe` to system PATH or configure the path in **Settings**.
- **`yt-dlp extraction errors`**: Keep dependencies updated with `pip install --upgrade yt-dlp`.
- **`PySide6 GUI display issues`**: Ensure graphic drivers are updated and Python version is 3.12+.

---

## License

This project is licensed under the [MIT License](LICENSE).
