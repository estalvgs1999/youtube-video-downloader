from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path


class Kind(str, Enum):
    VIDEO = "video"
    AUDIO = "audio"


class VideoQuality(str, Enum):
    BEST = "best"
    P2160 = "2160p"
    P1440 = "1440p"
    P1080 = "1080p"
    P720 = "720p"
    P480 = "480p"
    P360 = "360p"


class VideoFormat(str, Enum):
    MP4 = "mp4"
    MKV = "mkv"
    WEBM = "webm"


class AudioQuality(str, Enum):
    BEST = "best"
    K320 = "320k"
    K192 = "192k"
    K128 = "128k"


class AudioCodec(str, Enum):
    MP3 = "mp3"
    M4A = "m4a"
    AAC = "aac"
    OPUS = "opus"
    FLAC = "flac"


_VIDEO_HEIGHT: dict[VideoQuality, int | None] = {
    VideoQuality.BEST: None,
    VideoQuality.P2160: 2160,
    VideoQuality.P1440: 1440,
    VideoQuality.P1080: 1080,
    VideoQuality.P720: 720,
    VideoQuality.P480: 480,
    VideoQuality.P360: 360,
}

_AUDIO_BITRATE: dict[AudioQuality, str | None] = {
    AudioQuality.BEST: None,
    AudioQuality.K320: "320",
    AudioQuality.K192: "192",
    AudioQuality.K128: "128",
}


@dataclass
class DownloadOptions:
    url: str
    kind: Kind = Kind.VIDEO
    video_quality: VideoQuality = VideoQuality.BEST
    video_format: VideoFormat = VideoFormat.MP4
    audio_quality: AudioQuality = AudioQuality.BEST
    audio_codec: AudioCodec = AudioCodec.MP3
    output_dir: Path = field(default_factory=lambda: Path.home() / "Downloads")


def build_ydl_opts(opts: DownloadOptions) -> dict:
    """Return a yt-dlp options dict for the given DownloadOptions."""
    output_dir = opts.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    base: dict = {
        "outtmpl": str(output_dir / "%(title)s.%(ext)s"),
        "quiet": True,
        "no_warnings": True,
    }

    if opts.kind == Kind.AUDIO:
        bitrate = _AUDIO_BITRATE[opts.audio_quality]
        pp_args: dict = {"key": "FFmpegExtractAudio", "preferredcodec": opts.audio_codec.value}
        if bitrate:
            pp_args["preferredquality"] = bitrate
        base["format"] = "bestaudio/best"
        base["postprocessors"] = [pp_args]
    else:
        height = _VIDEO_HEIGHT[opts.video_quality]
        fmt = opts.video_format

        # Prefer codec that's natively compatible with the chosen container.
        # MP4 → H.264 (avc); WebM → VP9/AV1; MKV → no restriction.
        if fmt == VideoFormat.MP4:
            vcodec = "[vcodec^=avc]"
            acodec = "[acodec^=mp4a]"
        elif fmt == VideoFormat.WEBM:
            vcodec = "[vcodec^=vp]"
            acodec = ""
        else:  # MKV — accept anything
            vcodec = ""
            acodec = ""

        if height:
            h = f"[height<={height}]"
            base["format"] = (
                f"bestvideo{h}{vcodec}+bestaudio{h}{acodec}"
                f"/bestvideo{h}+bestaudio{h}"
                f"/best{h}/best"
            )
        else:
            base["format"] = (
                f"bestvideo{vcodec}+bestaudio{acodec}"
                f"/bestvideo+bestaudio/best"
            )
        base["merge_output_format"] = fmt.value

    return base
