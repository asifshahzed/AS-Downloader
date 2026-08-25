"""FFmpeg media converter and tools engine."""

from typing import Optional, List
from all_downloader.utils.ffmpeg_utils import (
    extract_audio,
    convert_video,
    trim_media,
    extract_frame,
    extract_frames_interval,
)


class MediaConverterEngine:
    """High-level engine for media processing tools."""

    def __init__(self, ffmpeg_path: Optional[str] = None):
        self.ffmpeg_path = ffmpeg_path

    def convert_format(self, input_file: str, output_file: str) -> str:
        """Convert input file to output_file based on target extension."""
        ext = output_file.rsplit(".", 1)[-1].lower()
        if ext in ["mp3", "m4a", "wav", "flac", "aac", "opus"]:
            return extract_audio(input_file, output_file, audio_format=ext, ffmpeg_path=self.ffmpeg_path)
        else:
            return convert_video(input_file, output_file, ffmpeg_path=self.ffmpeg_path)

    def trim(self, input_file: str, output_file: str, start_time: str, end_time: str) -> str:
        """Trim media between start_time and end_time."""
        return trim_media(input_file, output_file, start_time, end_time, ffmpeg_path=self.ffmpeg_path)

    def extract_single_frame(self, input_file: str, output_image: str, timestamp: str = "00:00:01") -> str:
        """Extract a single frame image."""
        return extract_frame(input_file, output_image, timestamp, ffmpeg_path=self.ffmpeg_path)

    def extract_interval_frames(self, input_file: str, output_pattern: str, interval: int = 10) -> List[str]:
        """Extract frame every N seconds."""
        return extract_frames_interval(input_file, output_pattern, interval, ffmpeg_path=self.ffmpeg_path)
