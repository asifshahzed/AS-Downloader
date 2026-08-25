"""Generic fallback platform adapter."""

from typing import Dict, Any, List
from all_downloader.platforms.base import PlatformAdapter
from all_downloader.core.models import MediaInfo, FormatInfo, SubtitleInfo, FormatType


class GenericAdapter(PlatformAdapter):
    """Fallback adapter for any media platform supported by backend."""

    @property
    def name(self) -> str:
        return "Generic"

    def can_handle(self, url: str) -> bool:
        return True  # Fallback for all valid URLs

    def extract_info(self, raw_data: Dict[str, Any], url: str) -> MediaInfo:
        title = raw_data.get("title") or raw_data.get("fulltitle") or "Untitled Media"
        uploader = raw_data.get("uploader") or raw_data.get("channel") or raw_data.get("creator") or "Unknown Creator"
        duration = raw_data.get("duration")
        thumbnail = raw_data.get("thumbnail")
        media_id = raw_data.get("id")
        extractor = raw_data.get("extractor_key") or "Other"

        formats: List[FormatInfo] = []
        raw_formats = raw_data.get("formats") or []
        for fmt in raw_formats:
            fmt_id = str(fmt.get("format_id", ""))
            ext = fmt.get("ext", "mp4")
            vcodec = fmt.get("vcodec")
            acodec = fmt.get("acodec")
            note = fmt.get("format_note") or fmt.get("format")
            filesize = fmt.get("filesize") or fmt.get("filesize_approx")
            fps = fmt.get("fps")
            tbr = fmt.get("tbr")
            width = fmt.get("width")
            height = fmt.get("height")
            resolution = f"{height}p" if height else (fmt.get("resolution") or None)

            # Determine type
            if vcodec != "none" and acodec != "none":
                ftype = FormatType.BOTH
            elif vcodec != "none":
                ftype = FormatType.VIDEO
            else:
                ftype = FormatType.AUDIO

            formats.append(
                FormatInfo(
                    format_id=fmt_id,
                    extension=ext,
                    resolution=resolution,
                    width=width,
                    height=height,
                    note=note,
                    vcodec=vcodec,
                    acodec=acodec,
                    filesize=filesize,
                    fps=fps,
                    tbr=tbr,
                    format_type=ftype,
                )
            )

        subtitles: List[SubtitleInfo] = []
        raw_subs = raw_data.get("subtitles") or {}
        for lang, sub_list in raw_subs.items():
            if sub_list:
                subtitles.append(
                    SubtitleInfo(
                        language_code=lang,
                        language_name=lang,
                        url=sub_list[0].get("url"),
                        ext=sub_list[0].get("ext", "vtt"),
                        is_auto_generated=False,
                    )
                )

        raw_auto_subs = raw_data.get("automatic_captions") or {}
        for lang, sub_list in raw_auto_subs.items():
            if sub_list and not any(s.language_code == lang for s in subtitles):
                subtitles.append(
                    SubtitleInfo(
                        language_code=lang,
                        language_name=f"{lang} (auto)",
                        url=sub_list[0].get("url"),
                        ext=sub_list[0].get("ext", "vtt"),
                        is_auto_generated=True,
                    )
                )

        return MediaInfo(
            url=url,
            platform=extractor,
            media_id=media_id,
            title=title,
            creator=uploader,
            duration=duration,
            thumbnail_url=thumbnail,
            description=raw_data.get("description"),
            upload_date=raw_data.get("upload_date"),
            view_count=raw_data.get("view_count"),
            like_count=raw_data.get("like_count"),
            tags=raw_data.get("tags") or [],
            formats=formats,
            subtitles=subtitles,
            raw_info=raw_data,
        )
