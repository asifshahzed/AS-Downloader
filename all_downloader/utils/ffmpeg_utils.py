"""Safe FFmpeg subprocess integration and media manipulation utilities."""

import os
import shutil
import subprocess
from pathlib import Path
from typing import Callable, List, Optional
from loguru import logger


def find_ffmpeg_executable(custom_path: Optional[str] = None) -> Optional[str]:
    """Find FFmpeg executable in system PATH, WinGet directory, or custom path."""
    if custom_path and os.path.isfile(custom_path) and os.access(custom_path, os.X_OK):
        return custom_path

    # Check system PATH
    found = shutil.which("ffmpeg")
    if found:
        return found

    # Check common Windows locations including WinGet packages
    user_home = Path.home()
    common_paths = [
        r"C:\ffmpeg\bin\ffmpeg.exe",
        r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
        user_home / "ffmpeg" / "bin" / "ffmpeg.exe",
        user_home / "AppData" / "Local" / "Microsoft" / "WinGet" / "Links" / "ffmpeg.exe",
    ]

    for cp in common_paths:
        p = Path(cp)
        if p.is_file():
            return str(p)

    # Search WinGet packages directory dynamically
    winget_pkg_dir = user_home / "AppData" / "Local" / "Microsoft" / "WinGet" / "Packages"
    if winget_pkg_dir.is_dir():
        matches = list(winget_pkg_dir.glob("**/ffmpeg.exe"))
        if matches:
            return str(matches[0])

    return None


def run_ffmpeg_command(
    args: List[str],
    ffmpeg_path: Optional[str] = None,
    progress_callback: Optional[Callable[[float], None]] = None,
) -> subprocess.CompletedProcess:
    """Execute FFmpeg command safely using subprocess argument array.
    
    NEVER constructs shell strings to avoid injection vulnerabilities.
    """
    exe = find_ffmpeg_executable(ffmpeg_path)
    if not exe:
        raise FileNotFoundError(
            "FFmpeg executable not found. Please install FFmpeg or set its path in Settings."
        )

    cmd = [exe, "-y"] + args

    logger.debug(f"Running FFmpeg command: {' '.join(cmd)}")

    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
        creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
    )

    stdout_data, stderr_data = process.communicate()

    if process.returncode != 0:
        logger.error(f"FFmpeg execution failed with code {process.returncode}: {stderr_data}")
        raise RuntimeError(f"FFmpeg error ({process.returncode}): {stderr_data[-500:]}")

    return subprocess.CompletedProcess(
        args=cmd,
        returncode=process.returncode,
        stdout=stdout_data,
        stderr=stderr_data,
    )


def extract_audio(
    input_file: str,
    output_file: str,
    audio_format: str = "mp3",
    bitrate: str = "320k",
    ffmpeg_path: Optional[str] = None,
) -> str:
    """Extract audio track from video file into requested format and bitrate."""
    args = ["-i", input_file, "-vn", "-b:a", bitrate, output_file]
    run_ffmpeg_command(args, ffmpeg_path=ffmpeg_path)
    return output_file


def convert_video(
    input_file: str,
    output_file: str,
    video_codec: str = "copy",
    audio_codec: str = "copy",
    ffmpeg_path: Optional[str] = None,
) -> str:
    """Convert video container format."""
    args = ["-i", input_file, "-c:v", video_codec, "-c:a", audio_codec, output_file]
    run_ffmpeg_command(args, ffmpeg_path=ffmpeg_path)
    return output_file


def trim_media(
    input_file: str,
    output_file: str,
    start_time: str,
    end_time: str,
    ffmpeg_path: Optional[str] = None,
) -> str:
    """Trim media file between start_time and end_time (HH:MM:SS format)."""
    args = ["-ss", start_time, "-to", end_time, "-i", input_file, "-c", "copy", output_file]
    run_ffmpeg_command(args, ffmpeg_path=ffmpeg_path)
    return output_file


def extract_frame(
    input_file: str,
    output_image: str,
    timestamp: str = "00:00:01",
    ffmpeg_path: Optional[str] = None,
) -> str:
    """Extract a single frame thumbnail at specified timestamp."""
    args = ["-ss", timestamp, "-i", input_file, "-vframes", "1", output_image]
    run_ffmpeg_command(args, ffmpeg_path=ffmpeg_path)
    return output_image


def extract_frames_interval(
    input_file: str,
    output_pattern: str,
    interval_seconds: int = 10,
    ffmpeg_path: Optional[str] = None,
) -> List[str]:
    """Extract frames every N seconds."""
    fps_expr = f"1/{interval_seconds}"
    args = ["-i", input_file, "-vf", f"fps={fps_expr}", output_pattern]
    run_ffmpeg_command(args, ffmpeg_path=ffmpeg_path)
    # Return output directory matching pattern
    out_dir = Path(output_pattern).parent
    return [str(f) for f in out_dir.glob("*") if f.is_file()]
