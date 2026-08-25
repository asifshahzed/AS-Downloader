# All-in-One Social Media Video Downloader — Python Desktop Application Specification

## 1. Project Overview

Build a professional, modular desktop application in Python called **All Downloader**.

The application is designed to download publicly accessible media from supported platforms, provide format/quality selection, manage downloads, convert media, organize files, and provide advanced desktop features.

### Important compliance principle

The application must respect platform terms, copyright rules, authentication requirements, robots/access controls, and applicable laws. It must **not** bypass private content, DRM, paywalls, authentication, security controls, or other access restrictions.

---

# 2. Recommended Technology Stack

## Core

- Python 3.12+
- PySide6 for desktop GUI
- Qt Model/View architecture
- SQLite for local database
- SQLAlchemy or lightweight repository layer
- `yt-dlp` or another legally appropriate media extraction backend
- FFmpeg for media processing
- `requests`/`httpx` for normal HTTP operations
- `asyncio` where appropriate
- `concurrent.futures` or Qt worker threads for background jobs
- `platformdirs` for application directories
- `pydantic` for configuration/data validation
- `loguru` or Python `logging` for logging
- `keyring` for securely storing non-sensitive application credentials/settings where needed

## Packaging

- PyInstaller for Windows executable
- Optional: Briefcase or Nuitka for alternative packaging strategies

## Testing

- pytest
- pytest-qt
- unittest.mock
- Integration-test fixtures with permitted test media

---

# 3. Recommended Architecture

Use a modular architecture:

```text
all_downloader/
│
├── app/
│   ├── main.py
│   ├── bootstrap.py
│   └── constants.py
│
├── ui/
│   ├── main_window.py
│   ├── pages/
│   ├── dialogs/
│   ├── widgets/
│   ├── models/
│   └── resources/
│
├── core/
│   ├── analyzer/
│   ├── downloader/
│   ├── queue/
│   ├── scheduler/
│   ├── converter/
│   ├── subtitles/
│   ├── metadata/
│   ├── thumbnails/
│   ├── organizer/
│   ├── duplicate_detector/
│   ├── notifications/
│   └── clipboard/
│
├── platforms/
│   ├── base.py
│   ├── registry.py
│   └── adapters/
│
├── database/
│   ├── models.py
│   ├── repository.py
│   └── migrations/
│
├── services/
│   ├── settings_service.py
│   ├── history_service.py
│   ├── statistics_service.py
│   ├── update_service.py
│   └── cloud_service.py
│
├── workers/
│   ├── analyzer_worker.py
│   ├── download_worker.py
│   ├── conversion_worker.py
│   └── batch_worker.py
│
├── utils/
│   ├── filenames.py
│   ├── paths.py
│   ├── validators.py
│   ├── formatting.py
│   └── logging.py
│
├── tests/
│
├── requirements.txt
├── pyproject.toml
└── README.md
```

---

# 4. Supported Platforms

Create a platform-adapter architecture rather than hard-coding platform logic into the GUI.

Potential supported sources:

- YouTube
- YouTube Shorts
- Facebook
- Instagram
- Instagram Reels
- TikTok
- X/Twitter
- Reddit
- Pinterest
- LinkedIn
- Threads
- Snapchat
- Vimeo
- Dailymotion
- Twitch
- Tumblr
- VK
- Rumble
- Odysee
- SoundCloud
- Bandcamp
- Mixcloud
- Audiomack

Actual support must depend on the current extraction backend and each platform's terms/access rules.

---

# 5. URL Analyzer

The analyzer must:

- Accept a URL
- Validate URL syntax
- Detect supported platform
- Detect media/content type
- Detect playlist where supported
- Extract metadata
- Extract thumbnail
- Detect duration
- Detect uploader/creator
- Detect available formats
- Detect available video resolutions
- Detect audio formats
- Detect available subtitles
- Return structured analysis data

Example model:

```python
MediaInfo(
    url="...",
    platform="youtube",
    title="Example Video",
    creator="Example Creator",
    duration=120,
    thumbnail_url="...",
    formats=[...],
    subtitles=[...],
)
```

---

# 6. Smart Download

Provide a single:

**Smart Download**

button.

The system should automatically:

1. Analyze the URL.
2. Select the best permitted/available quality.
3. Select compatible video/audio streams.
4. Download required streams.
5. Merge streams when necessary.
6. Select an appropriate container.
7. Generate a safe filename.
8. Save the file to the configured destination.
9. Optionally save thumbnail, subtitles, and metadata.

---

# 7. Video Quality Options

Support whatever the source actually provides:

- Best available
- 144p
- 240p
- 360p
- 480p
- 540p
- 720p
- 1080p
- 1440p
- 2160p / 4K
- 4320p / 8K where available

Never advertise a quality that the source does not actually provide.

---

# 8. Video Formats

Support, where technically compatible:

- MP4
- WebM
- MKV
- Original format

Potential codecs:

- H.264
- H.265/HEVC
- VP9
- AV1

The application should avoid unnecessary transcoding when a direct compatible stream already exists.

---

# 9. Audio Download

Provide:

- Video → Audio
- MP3
- M4A
- AAC
- WAV
- FLAC where appropriate
- Opus

Quality presets:

- 64 kbps
- 96 kbps
- 128 kbps
- 160 kbps
- 192 kbps
- 256 kbps
- 320 kbps

Do not claim that transcoding to a higher bitrate improves source quality.

---

# 10. Thumbnail System

Features:

- Thumbnail preview
- Highest available thumbnail
- Original thumbnail where available
- Save thumbnail
- JPG/PNG/WebP where source/backend permits
- Custom thumbnail filename

---

# 11. Subtitle System

Detect available subtitles/captions.

Formats:

- SRT
- VTT
- TXT
- ASS where supported

Features:

- Download original subtitles
- Select language
- Download multiple languages
- Save subtitles separately
- Embed subtitles when technically supported

The app must clearly distinguish source-provided subtitles from subtitles generated locally.

---

# 12. Metadata

Extract where available:

- Title
- Description
- Creator
- Channel
- Author
- Upload date
- Duration
- View count
- Like count
- Tags
- Hashtags
- Category
- Thumbnail
- Source URL

Allow:

- JSON export
- Metadata preservation during conversion where possible
- Optional metadata embedding

---

# 13. Batch Downloader

Support multiple URLs.

Input methods:

- Paste multiple URLs
- Import TXT
- Import CSV
- Drag and drop text files
- Playlist URLs where supported

Features:

- Analyze all
- Download all
- Pause queue
- Resume queue
- Cancel queue
- Retry failed jobs
- Skip duplicates
- Set concurrency
- Set priority

---

# 14. Download Manager

Each task should expose:

- Title
- Platform
- Status
- Progress
- Speed
- Downloaded bytes
- Total bytes
- ETA
- Destination
- Error state

Statuses:

```text
WAITING
ANALYZING
DOWNLOADING
PROCESSING
MERGING
CONVERTING
COMPLETED
FAILED
CANCELLED
PAUSED
```

Controls:

- Start
- Pause
- Resume
- Cancel
- Retry
- Remove
- Open file
- Open folder

---

# 15. Download Queue

Implement a persistent queue.

Settings:

- Maximum concurrent downloads
- Priority
- Retry count
- Retry delay
- Automatic retry
- Queue pause/resume

The queue should survive application restart where practical.

---

# 16. Smart File Organization

Default:

```text
Downloads/
├── YouTube/
├── Instagram/
├── TikTok/
├── Facebook/
├── Reddit/
├── Twitter/
├── Pinterest/
└── Other/
```

Optional creator/date organization:

```text
Downloads/
└── {creator}/
    └── {platform}/
        └── {date}/
            └── {filename}
```

Filename variables:

```text
{title}
{creator}
{platform}
{date}
{id}
{quality}
{extension}
```

Implement filename sanitization for Windows/macOS/Linux.

---

# 17. Duplicate Detection

Use several levels:

1. Source media ID where available
2. Normalized URL
3. Existing filename
4. File hash
5. File size + metadata as a fallback

Actions:

- Skip
- Replace
- Rename
- Ask user

---

# 18. Download History

Store:

- Title
- URL
- Platform
- Date/time
- File path
- File size
- Format
- Quality
- Status

Actions:

- Open file
- Open folder
- Copy URL
- Redownload
- Remove history entry

---

# 19. Favorites

Allow users to save:

- URLs
- Creators
- Channels
- Playlists
- Download presets

---

# 20. Notifications

Notify on:

- Analysis complete
- Download started
- Download completed
- Download failed
- Conversion completed
- Queue completed

Use Qt desktop notifications or platform-native notification APIs where available.

---

# 21. Scheduler

Allow:

- Specific date/time
- Daily schedule
- Weekly schedule
- Queue scheduling

Optional network-aware scheduling should use operating-system APIs rather than assuming network type.

---

# 22. Network Controls

Settings:

- Maximum download speed
- Unlimited speed
- Maximum simultaneous downloads
- Connection timeout
- Retry delay

Do not implement mechanisms intended to evade platform rate limits or access controls.

---

# 23. Clipboard Monitor

Optional feature.

When enabled:

1. Monitor clipboard changes.
2. Detect supported public media URLs.
3. Show a small notification.
4. Offer:
   - Analyze
   - Download
   - Ignore

Add a toggle so users can disable clipboard monitoring.

---

# 24. Drag and Drop

Support dropping:

- URLs
- TXT files
- CSV files
- Multiple URLs

into the main window.

---

# 25. Conversion Engine

Use FFmpeg as the media-processing engine.

Possible output:

- MP4
- MKV
- WebM
- MP3
- M4A
- WAV
- AAC
- FLAC

Video options:

- Resolution
- FPS
- Codec
- Bitrate

Audio options:

- Codec
- Bitrate
- Sample rate
- Channels

Always validate FFmpeg exit codes and capture stderr for useful error messages.

---

# 26. Basic Media Tools

Optional tools:

## Video

- Trim
- Crop
- Resize
- Rotate
- Change FPS
- Compress
- Extract frame

## Audio

- Trim
- Normalize
- Convert
- Change bitrate

These should be separated from the downloader to keep the core workflow simple.

---

# 27. Frame Extraction

Features:

- Capture current frame
- Extract frame at timestamp
- JPG
- PNG
- Batch frame extraction
- Extract frame every N seconds

---

# 28. Main GUI

Recommended navigation:

```text
Home
Downloads
Queue
History
Favorites
Tools
Statistics
Settings
```

Main Home page:

```text
┌────────────────────────────────────────────┐
│              ALL DOWNLOADER                 │
├────────────────────────────────────────────┤
│                                            │
│  Paste URL                                 │
│  [____________________________________]    │
│                                            │
│          [ ⚡ SMART DOWNLOAD ]              │
│                                            │
├────────────────────────────────────────────┤
│  Recent Downloads                           │
│                                            │
│  Video A        ████████████░░  82%        │
│  Video B        Completed                  │
│                                            │
└────────────────────────────────────────────┘
```

---

# 29. Analysis Result UI

After analysis:

```text
Thumbnail

Title
Creator
Platform
Duration

Video:
[ Best Available ▼ ]
[ MP4 ▼ ]

Audio:
[ Best Available ▼ ]

[ Download Video ]
[ Download Audio ]
[ Smart Download ]
```

Also show:

- Available subtitles
- Thumbnail download
- Metadata options

---

# 30. Settings

## General

- Theme
- Language
- Startup behavior
- Notifications

## Downloads

- Default directory
- Default quality
- Default format
- Concurrent downloads
- Retry count

## Naming

- Filename template
- Folder template
- Duplicate behavior

## Network

- Speed limit
- Timeout
- Retry delay

## Advanced

- FFmpeg path
- Temporary directory
- Logging level
- Backend configuration

---

# 31. Themes

Support:

- Light
- Dark
- System

Optional:

- AMOLED dark
- Custom accent color

Use Qt stylesheets carefully and keep accessibility in mind.

---

# 32. Statistics Dashboard

Show:

- Total downloads
- Successful downloads
- Failed downloads
- Total downloaded data
- Average download size
- Downloads by platform
- Downloads by format
- Downloads by quality

Example:

```text
Total Downloads: 1,284
Successful: 1,256
Failed: 28
Total Data: 186.4 GB
Success Rate: 97.8%
```

---

# 33. Search and Filters

Search history by:

- Title
- Creator
- Platform
- URL

Filters:

- Today
- This week
- This month
- Custom date
- Completed
- Failed
- Audio
- Video

---

# 34. Keyboard Shortcuts

Recommended:

```text
Ctrl + V    Paste URL
Enter       Analyze
Ctrl + D    Download
Ctrl + P    Pause
Ctrl + R    Retry
Ctrl + H    History
Ctrl + ,    Settings
```

Allow users to customize shortcuts later.

---

# 35. Download Presets

Examples:

## YouTube HD

```text
Quality: Best
Format: MP4
Audio: Best
Subtitles: Off
Thumbnail: On
```

## Music

```text
Format: MP3
Quality: 320 kbps
Metadata: On
Cover: On
```

## Archive

```text
Quality: Best available
Original/compatible format
Metadata: On
Thumbnail: On
Subtitles: On
```

Allow users to create custom presets.

---

# 36. Browser Integration

Optional browser extension:

- Chrome
- Edge
- Firefox

The extension should send a publicly accessible URL to the desktop application.

Do not design the extension to bypass authentication, private content restrictions, DRM, or other security controls.

---

# 37. Cloud Integration

Optional:

- Google Drive
- Dropbox
- OneDrive
- S3-compatible storage

Workflow:

```text
Download
   ↓
Local file
   ↓
Upload to cloud
   ↓
Completed
```

Cloud credentials should be handled using secure OAuth flows and secure local credential storage.

---

# 38. AI Features

Optional advanced module.

## AI filename generator

Convert messy filenames into clean names.

## AI organization

Classify media by:

- Business
- Finance
- Education
- Entertainment
- Documentary
- News
- Sports
- Technology

## AI subtitle tools

For user-provided or legally available subtitle content:

- Clean subtitles
- Translate subtitles
- Summarize
- Generate chapters
- Generate keywords

AI features should be optional and disabled by default if they require external API usage.

---

# 39. Multi-language UI

Initial languages:

- English
- Urdu
- Arabic
- Hindi
- Spanish
- French
- German
- Portuguese
- Turkish
- Indonesian
- Bengali
- Chinese

Use Qt `.ts` translation files rather than hard-coding UI text.

---

# 40. User Profiles

Allow profiles such as:

### YouTube HD

Best available → MP4

### Music

MP3 → 320 kbps

### Mobile

720p → MP4

### Archive

Best available + metadata + subtitles + thumbnail

---

# 41. Security

Implement:

- HTTPS for network communication
- Secure temporary directories
- Temporary-file cleanup
- File-type validation
- Filename sanitization
- Safe path handling
- Permission checks
- Controlled subprocess execution
- No shell-string command injection
- Secure credential storage
- Minimal telemetry
- User-controlled logs

Never execute downloaded files automatically.

---

# 42. Error Handling

Use human-readable errors.

Example:

```text
Download Failed

Reason:
The requested format is unavailable.

Actions:
[ Retry ]
[ Select Another Format ]
[ View Details ]
```

Error categories:

- Invalid URL
- Unsupported platform
- Content unavailable
- Network failure
- Format unavailable
- Storage error
- Permission error
- FFmpeg error
- Timeout
- Rate limit
- Backend error

Log technical details separately.

---

# 43. Logging

Use structured application logging.

Levels:

- DEBUG
- INFO
- WARNING
- ERROR
- CRITICAL

Log:

- Application events
- Analyzer errors
- Download errors
- FFmpeg errors
- Queue events

Do not log passwords, tokens, cookies, or sensitive credentials.

---

# 44. Database

Use SQLite.

Suggested tables:

```text
downloads
media_items
formats
history
favorites
presets
settings
scheduled_jobs
statistics
```

Example `downloads` fields:

```text
id
url
platform
title
creator
status
quality
format
file_path
file_size
created_at
completed_at
error_message
```

---

# 45. Worker Architecture

Never perform downloads or FFmpeg processing on the GUI thread.

Use worker objects/tasks.

Example:

```text
GUI
 │
 ├── Analyzer Worker
 │
 ├── Download Worker
 │
 ├── Conversion Worker
 │
 └── Queue Manager
```

Workers communicate with the GUI through Qt signals.

Example:

```python
progress_changed.emit(percent)
speed_changed.emit(speed)
status_changed.emit(status)
error_occurred.emit(message)
completed.emit(result)
```

---

# 46. Queue Manager

The queue manager should:

1. Receive download jobs.
2. Validate jobs.
3. Schedule workers.
4. Enforce concurrency limits.
5. Track status.
6. Handle retries.
7. Persist queue state.
8. Emit GUI updates.
9. Handle shutdown gracefully.

---

# 47. Platform Adapter Interface

Create an abstract interface:

```python
class PlatformAdapter:
    name: str

    def can_handle(self, url: str) -> bool:
        ...

    def analyze(self, url: str):
        ...

    def get_formats(self, media):
        ...

    def download(self, media, format_id, destination):
        ...
```

The GUI should never contain platform-specific extraction code.

---

# 48. Backend Abstraction

Create a media backend interface so the application is not permanently tied to one extraction library.

```python
class MediaBackend:
    def analyze(self, url):
        ...

    def download(self, media, options):
        ...

    def get_subtitles(self, media):
        ...
```

This makes future backend replacement easier.

---

# 49. FFmpeg Integration

Use `subprocess` safely.

Never construct shell commands from raw user input.

Prefer argument lists:

```python
subprocess.run(
    [
        ffmpeg_path,
        "-i",
        input_file,
        "-c:v",
        "copy",
        output_file,
    ],
    check=True,
)
```

Capture:

- stdout
- stderr
- return code

Parse progress when possible.

---

# 50. File Management

Use:

```python
from pathlib import Path
```

Never manually concatenate filesystem paths.

Example:

```python
output_dir = Path(download_directory)
output_file = output_dir / safe_filename
```

Validate that the final path remains inside the intended download directory.

---

# 51. Application Directories

Use `platformdirs`.

Example structure:

```text
Application Data/
├── config/
├── database/
├── logs/
├── cache/
└── temp/
```

Do not store large media files inside application-data directories by default.

---

# 52. Graceful Shutdown

When closing:

1. Stop accepting new jobs.
2. Ask active jobs to stop.
3. Persist queue state.
4. Clean temporary files safely.
5. Close database.
6. Stop worker threads.
7. Exit application.

On next launch, offer:

> Resume unfinished downloads?

---

# 53. Testing Strategy

## Unit tests

Test:

- URL validation
- Platform detection
- Filename sanitization
- Format selection
- Queue logic
- Duplicate detection
- Settings
- Database repository

## Integration tests

Test:

- Analyzer
- Download pipeline
- FFmpeg processing
- Subtitle pipeline
- Metadata extraction

Use only permitted test content.

## GUI tests

Use `pytest-qt`.

Test:

- Main window
- URL input
- Analyze button
- Download dialog
- Queue
- Settings
- Error dialogs

---

# 54. Performance

Requirements:

- GUI must remain responsive during downloads.
- Downloads must run outside the GUI thread.
- Large files must use streaming rather than loading into RAM.
- Multiple downloads should be configurable.
- Temporary files should be cleaned automatically.
- Database operations should not block the UI.

---

# 55. Accessibility

Support:

- Keyboard navigation
- Visible focus states
- Tooltips
- Screen-reader-friendly labels
- Adjustable UI scaling
- High-contrast-friendly design
- Clear error messages

---

# 56. Packaging

Windows:

```text
AllDownloader.exe
```

Include:

- Python runtime
- Application code
- Required Python dependencies
- FFmpeg binaries if licensing/distribution requirements are satisfied
- Icons
- Translations

Recommended build:

```text
pyinstaller --windowed --name AllDownloader app/main.py
```

The final distribution should be tested on a clean Windows machine.

---

# 57. Project Development Phases

## Phase 1 — MVP

Implement:

- PySide6 GUI
- URL input
- URL analysis
- Platform detection
- Format selection
- Video download
- Audio download
- MP4/MP3
- Progress
- Cancel
- Basic history
- FFmpeg integration
- SQLite

## Phase 2 — Advanced Downloader

Add:

- Batch downloads
- Queue
- Retry
- Pause/resume
- Playlist handling
- Subtitles
- Thumbnails
- Metadata
- Duplicate detection
- Smart folders
- Presets

## Phase 3 — Professional Desktop App

Add:

- Scheduler
- Clipboard monitor
- Drag/drop
- Statistics
- Notifications
- Conversion tools
- Frame extraction
- Search/filter
- Favorites
- Dark/light/system themes

## Phase 4 — Premium Features

Add:

- Browser extension
- Cloud upload
- AI organization
- AI subtitle tools
- Multi-language UI
- User profiles
- Auto-update
- Advanced diagnostics

---

# 58. Recommended MVP GUI Pages

```text
Home
Downloads
Queue
History
Favorites
Tools
Statistics
Settings
```

Do not overload the Home page with every advanced setting.

Keep the default workflow:

```text
Paste URL
   ↓
Analyze
   ↓
Choose format/quality
   ↓
Download
   ↓
Progress
   ↓
Completed
```

---

# 59. Recommended Core Data Models

```python
MediaInfo
FormatInfo
SubtitleInfo
DownloadJob
DownloadResult
DownloadSettings
Preset
HistoryItem
FavoriteItem
ScheduledJob
AppSettings
```

Use typed models with clear validation.

---

# 60. Definition of Done

The application is ready for its first production release when:

- GUI is responsive.
- Supported public URLs can be analyzed reliably.
- Available formats are displayed correctly.
- Downloads run in background workers.
- Progress is accurate enough for the backend.
- FFmpeg processing works.
- Failed downloads can be retried.
- Queue survives application restart.
- Files are safely named.
- Duplicate behavior works.
- History works.
- Settings persist.
- Logs contain useful diagnostics.
- No credentials or sensitive data are unnecessarily logged.
- The application does not bypass access controls.
- Windows executable works on a clean test machine.
- Unit/integration/GUI tests pass.

---

# 61. Final Product Vision

The finished application should feel like a professional desktop media manager rather than a basic downloader.

Core experience:

```text
             ALL DOWNLOADER
                   │
                   ▼
             Paste URL
                   │
                   ▼
              Analyze URL
                   │
       ┌───────────┼───────────┐
       ▼           ▼           ▼
     Video       Audio      Metadata
       │           │           │
       ▼           ▼           ▼
    Quality      Format      Subtitle
       │           │           │
       └───────────┼───────────┘
                   ▼
             Download Queue
                   │
                   ▼
          Download / Merge
                   │
                   ▼
          Convert if needed
                   │
                   ▼
        Organize + Save File
                   │
                   ▼
              History
                   │
                   ▼
             Statistics
```

The architecture should remain modular so that platform adapters, media backends, converters, cloud providers, and AI services can be added or replaced independently.
