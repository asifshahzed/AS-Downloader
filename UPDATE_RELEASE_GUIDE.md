# Developer Release & Automatic Update Guide for AS Downloader

This guide details the step-by-step workflow for publishing new releases of **AS Downloader** to GitHub Releases so installed desktop clients detect, download, verify, and apply updates automatically.

---

## 1. Release Versioning Rules

AS Downloader uses **Semantic Versioning** (`MAJOR.MINOR.PATCH`):
- `APP_VERSION = "1.0.0"` in [`all_downloader/app/constants.py`](file:///d:/Desktop%20App%20Development/Social%20Downloder/all_downloader/app/constants.py) is the single authoritative application version.
- **Stable Releases**: Tagged as `v1.0.1`, `v1.1.0`, `v2.0.0`.
- **Beta / Pre-Releases**: Tagged as `v1.1.0-beta.1`, `v2.0.0-rc.1` (check **"This is a pre-release"** on GitHub).

---

## 2. Release Publication Workflow

### Step 1: Bump Application Version
1. Open [`all_downloader/app/constants.py`](file:///d:/Desktop%20App%20Development/Social%20Downloder/all_downloader/app/constants.py) and update `APP_VERSION`:
   ```python
   APP_VERSION = "1.0.1"
   ```
2. Update [`CHANGELOG.md`](file:///d:/Desktop%20App%20Development/Social%20Downloder/CHANGELOG.md) with details of new features, fixes, and improvements.

### Step 2: Build Application Binaries
Build the production PyInstaller bundle:
```bash
pyinstaller AllDownloader.spec --noconfirm
```
This generates the packaged bundle at `dist/ASDownloader/`.

### Step 3: Create Zip Package or Installer Executable
Compress the output folder into a release ZIP or installer EXE:
```powershell
Compress-Archive -Path "dist/ASDownloader/*" -DestinationPath "dist/ASDownloader-1.0.1-Setup.zip"
```
Or create `ASDownloader-1.0.1-Setup.exe`.

### Step 4: Calculate SHA-256 Checksum
Generate the SHA-256 hash of the release package:
```powershell
Get-FileHash -Algorithm SHA256 "dist/ASDownloader-1.0.1-Setup.zip"
```
Example Output:
`5f89a9c8b746193796d11a76f2b4e72d2427a1571439265f241a7e20e8b284f1`

### Step 5: Publish GitHub Release
1. Navigate to your GitHub repository: `https://github.com/asifshahzed/AS-Downloader/releases/new`
2. Enter tag name: `v1.0.1`
3. Enter release title: `AS Downloader v1.0.1`
4. Paste release notes in Markdown format, including the SHA-256 hash:
   ```markdown
   ## What's New in v1.0.1

   ### Fixed
   - Fixed YouTube 1080p & 4K resolution extraction
   - Fixed white-on-white dialog box styling

   ### Added
   - Automatic update checking system via GitHub Releases

   SHA256: 5f89a9c8b746193796d11a76f2b4e72d2427a1571439265f241a7e20e8b284f1
   ```
5. Attach binary asset (`ASDownloader-1.0.1-Setup.zip` or `ASDownloader-1.0.1-Setup.exe`).
6. Click **Publish Release**.

---

## 3. Automatic Update Verification Flow

Once published, running AS Downloader clients will automatically:
1. Detect release `v1.0.1` on startup or via **Settings -> Updates & About -> Check for Updates**.
2. Compare versions semantically (`1.0.1 > 1.0.0`).
3. Display custom dark theme update dialog with release notes.
4. Download asset asynchronously with progress percentage, speed, and ETA.
5. Verify SHA-256 checksum against release notes.
6. Launch `standalone_updater.py`, backup `v1.0.0`, replace files, verify installation, and restart application.
