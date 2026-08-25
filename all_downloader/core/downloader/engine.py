"""Downloader Engine utilizing yt-dlp backend with progress tracking."""

import os
import yt_dlp
from pathlib import Path
from typing import Callable, Optional, Dict, Any, cast
from loguru import logger

from all_downloader.core.models import DownloadOptions, FormatType
from all_downloader.utils.filenames import sanitize_filename
from all_downloader.utils.ffmpeg_utils import find_ffmpeg_executable


class DownloadEngine:
    """Core media downloading engine with smart FFmpeg fallback handling."""

    def __init__(self, ffmpeg_path: Optional[str] = None):
        self.ffmpeg_path = ffmpeg_path

    def download(
        self,
        options: DownloadOptions,
        progress_callback: Optional[Callable[[Dict[str, Any]], None]] = None,
        cancel_check: Optional[Callable[[], bool]] = None,
    ) -> str:
        """Download media based on options and return the final destination file path."""
        out_dir = Path(options.destination_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        output_template = str(out_dir / "%(title)s.%(ext)s")

        # Dynamically verify FFmpeg location
        resolved_ffmpeg = find_ffmpeg_executable(self.ffmpeg_path)

        # Build yt-dlp format selector string
        format_spec = self._build_format_spec(options, has_ffmpeg=bool(resolved_ffmpeg))

        base_opts: Dict[str, Any] = {
            "outtmpl": output_template,
            "format": format_spec,
            "quiet": True,
            "no_warnings": True,
            "writethumbnail": options.download_thumbnail,
            "writesubtitles": options.embed_subtitles or bool(options.subtitle_langs),
            "subtitleslangs": options.subtitle_langs if options.subtitle_langs else ["en"],
            "http_headers": {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
                "Accept-Language": "en-US,en;q=0.9",
            },
        }

        if resolved_ffmpeg:
            base_opts["ffmpeg_location"] = resolved_ffmpeg
            base_opts["merge_output_format"] = options.format if options.format in ["mp4", "mkv", "webm"] else "mp4"
            base_opts["embedsubtitles"] = options.embed_subtitles

            if options.download_type == FormatType.AUDIO or options.format in ["mp3", "m4a", "wav", "flac", "aac", "opus"]:
                target_audio = options.audio_format or options.format if options.format in ["mp3", "m4a", "wav", "flac", "aac", "opus"] else "mp3"
                base_opts["postprocessors"] = [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": target_audio,
                        "preferredquality": options.audio_bitrate.replace("k", ""),
                    }
                ]
        else:
            logger.warning("FFmpeg not detected! High-resolution DASH video and audio merging requires FFmpeg.")

        if options.speed_limit_kbps and options.speed_limit_kbps > 0:
            base_opts["ratelimit"] = options.speed_limit_kbps * 1024

        def _yt_dlp_hook(d: Dict[str, Any]):
            if cancel_check and cancel_check():
                raise RuntimeError("Download cancelled by user.")

            if progress_callback:
                status = d.get("status")
                downloaded = d.get("downloaded_bytes", 0)
                total = d.get("total_bytes") or d.get("total_bytes_estimate", 0)
                speed = d.get("speed", 0.0) or 0.0
                eta = d.get("eta")

                percent = 0.0
                if total and total > 0:
                    percent = (downloaded / total) * 100.0

                progress_callback({
                    "status": status,
                    "downloaded_bytes": downloaded,
                    "total_bytes": total,
                    "speed_bytes_sec": speed,
                    "eta_seconds": eta,
                    "progress_percent": round(percent, 2),
                    "filename": d.get("filename"),
                })

        base_opts["progress_hooks"] = [_yt_dlp_hook]

        logger.info(f"Starting download for URL: {options.url} into {out_dir} (FFmpeg: {bool(resolved_ffmpeg)})")

        info = None
        filename = None
        last_err = None

        # Strategy 1: Standard download
        try:
            with yt_dlp.YoutubeDL(cast(Any, base_opts)) as ydl:
                info = ydl.extract_info(options.url, download=True)
                if info:
                    filename = ydl.prepare_filename(info)
        except Exception as err:
            last_err = err

        # Strategy 2: Browser cookies fallback if bot verification requested
        if not info:
            primary_err = last_err
            for browser in ["chrome", "edge", "firefox", "brave"]:
                try:
                    retry_opts = dict(base_opts)
                    retry_opts["cookiesfrombrowser"] = (browser,)
                    with yt_dlp.YoutubeDL(cast(Any, retry_opts)) as ydl:
                        info = ydl.extract_info(options.url, download=True)
                        if info:
                            filename = ydl.prepare_filename(info)
                            logger.info(f"Download succeeded using {browser} browser cookies.")
                            break
                except Exception as b_err:
                    err_str = str(b_err)
                    if "could not find" in err_str and "cookies database" in err_str:
                        logger.debug(f"Cookie DB for {browser} not found: {err_str}")
                    else:
                        last_err = b_err

            if not info and primary_err:
                last_err = primary_err

        if not info:
            err_msg = str(last_err or "Unknown download error")
            if "Sign in to confirm" in err_msg:
                raise RuntimeError(
                    "YouTube requested bot verification. Please log into YouTube in Chrome/Edge/Firefox or retry."
                )
            raise RuntimeError(f"Download failed: {err_msg}")

        if not filename:
            filename = yt_dlp.YoutubeDL(cast(Any, base_opts)).prepare_filename(info)

        if not filename:
            raise RuntimeError("Could not determine downloaded file path.")
        
        # If audio extraction was done with FFmpeg, ext might change
        if resolved_ffmpeg and (options.download_type == FormatType.AUDIO or options.format in ["mp3", "m4a", "wav", "flac"]):
            target_ext = options.audio_format or options.format if options.format in ["mp3", "m4a", "wav", "flac"] else "mp3"
            stem = Path(filename).stem
            filename = str(Path(filename).parent / f"{stem}.{target_ext}")

        if not os.path.exists(filename):
            stem = Path(filename).stem
            parent = Path(filename).parent
            matching = list(parent.glob(f"{stem}.*"))
            if matching:
                filename = str(matching[0])

        self._verify_downloaded_resolution(filename, options.quality, resolved_ffmpeg)
        logger.info(f"Download finished successfully: {filename}")
        return filename

    def _verify_downloaded_resolution(self, filename: str, requested_quality: str, ffmpeg_exe: Optional[str]) -> None:
        """Inspect downloaded video file via ffprobe to verify resolution."""
        if not ffmpeg_exe or not os.path.isfile(filename):
            return

        ffprobe_exe = str(Path(ffmpeg_exe).parent / "ffprobe.exe")
        if not os.path.isfile(ffprobe_exe):
            ffprobe_exe = str(Path(ffmpeg_exe).parent / "ffprobe")
            if not os.path.isfile(ffprobe_exe):
                return

        try:
            import subprocess
            cmd = [
                ffprobe_exe,
                "-v", "error",
                "-select_streams", "v:0",
                "-show_entries", "stream=width,height",
                "-of", "csv=p=0",
                filename,
            ]
            res = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
            if res.returncode == 0 and res.stdout.strip():
                parts = res.stdout.strip().split(",")
                if len(parts) >= 2:
                    w, h = int(parts[0].strip()), int(parts[1].strip())
                    logger.info(f"Verified video output dimensions: {w}x{h} for '{Path(filename).name}' (Requested quality: {requested_quality})")
        except Exception as ve:
            logger.debug(f"Resolution verification skipped: {ve}")

    def _build_format_spec(self, options: DownloadOptions, has_ffmpeg: bool = True) -> str:
        """Construct yt-dlp format string matching quality and format preferences."""
        if options.format_id:
            return options.format_id

        if options.download_type == FormatType.AUDIO or options.format in ["mp3", "m4a", "wav", "flac"]:
            return "bestaudio/best"

        if not has_ffmpeg:
            return "best[ext=mp4]/best/b"

        q = options.quality.lower()
        if q in ["best", "original quality", "original"]:
            return "bestvideo+bestaudio/best"
        
        digits = "".join(filter(str.isdigit, q))
        if digits:
            h = int(digits)
            return f"bestvideo[height<={h}]+bestaudio/best[height<={h}]/best"

        return "bestvideo+bestaudio/best"

