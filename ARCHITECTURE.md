# ALL DOWNLOADER — Architecture Overview

ALL DOWNLOADER follows a clean, modular desktop architecture separating the PySide6 Presentation Layer from Core Business Services, Data Storage, Platform Adapters, and Background Workers.

## High-Level Architecture Diagram

```text
┌────────────────────────────────────────────────────────┐
│               PySide6 Presentation UI                  │
│   (MainWindow, NavBar, HomePage, DownloadsPage, etc.)  │
└──────────────────────────┬─────────────────────────────┘
                           │ Signals & Slots
                           ▼
┌────────────────────────────────────────────────────────┐
│                   Background Workers                   │
│ (AnalyzerWorker, DownloadWorker, ConversionWorker, etc.)│
└──────┬───────────────────┬────────────────────┬────────┘
       │                   │                    │
       ▼                   ▼                    ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────────┐
│  Platforms   │   │  Core Engine │   │ SQLite Persistence│
│  Adapters    │   │  (yt-dlp &   │   │  (SQLAlchemy DB, │
│  Registry    │   │   FFmpeg)    │   │   Repository)    │
└──────────────┘   └──────────────┘   └──────────────────┘
```

## Directory Responsibilities

- **`all_downloader/app`**: Entry points, application bootstrap, and global constants.
- **`all_downloader/ui`**: PySide6 GUI windows, navigation bar, page views, widgets, and QSS stylesheets.
- **`all_downloader/core`**: Core domain models, URL analyzer, downloading engine, queue manager, smart file organizer, duplicate detector, clipboard monitor, and notifications.
- **`all_downloader/platforms`**: Abstract platform adapter pattern and registry for YouTube, Instagram, TikTok, Twitter/X, and generic media handlers.
- **`all_downloader/database`**: SQLite engine setup, SQLAlchemy ORM tables (`downloads`, `history`, `favorites`, `presets`, `settings`, `statistics`), and Repository CRUD layer.
- **`all_downloader/services`**: High-level application services (`settings_service`, `history_service`, `statistics_service`, `preset_service`, `favorite_service`).
- **`all_downloader/workers`**: Dedicated `QThread` workers handling long-running background tasks to prevent main GUI freezes.
- **`all_downloader/utils`**: Cross-platform path resolution (`platformdirs`), URL validators, filename sanitizers, formatting helpers, loguru logging, and safe FFmpeg process execution.
