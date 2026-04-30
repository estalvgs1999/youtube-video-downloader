from __future__ import annotations

import threading
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import yt_dlp

from ytdl.core.ffmpeg_check import FFMPEG_INSTALL_HINT, ffmpeg_available
from ytdl.core.options import DownloadOptions, Kind, build_ydl_opts


class DownloadError(Exception):
    pass


@dataclass
class ProgressEvent:
    status: str  # "downloading" | "finished" | "error"
    percent: float = 0.0
    speed: str = ""
    eta: str = ""
    filename: str = ""
    error: str = ""


ProgressCallback = Callable[[ProgressEvent], None]


def _make_hook(callback: ProgressCallback | None) -> Callable:
    def hook(d: dict) -> None:
        if callback is None:
            return
        status = d.get("status", "")
        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 1
            downloaded = d.get("downloaded_bytes", 0)
            percent = min(downloaded / total, 1.0) * 100
            speed_raw = d.get("speed") or 0
            speed = f"{speed_raw / 1_048_576:.1f} MB/s" if speed_raw else ""
            eta_raw = d.get("eta")
            eta = f"{eta_raw}s" if eta_raw is not None else ""
            filename = Path(d.get("filename", "")).name
            callback(
                ProgressEvent(
                    status="downloading",
                    percent=percent,
                    speed=speed,
                    eta=eta,
                    filename=filename,
                )
            )
        elif status == "finished":
            filename = Path(d.get("filename", "")).name
            callback(ProgressEvent(status="finished", percent=100.0, filename=filename))

    return hook


def download(
    opts: DownloadOptions,
    on_progress: ProgressCallback | None = None,
    cancel_event: threading.Event | None = None,
) -> Path:
    """Download a YouTube video/audio according to opts. Returns the output file path."""
    if opts.kind == Kind.AUDIO or opts.video_quality.value in ("1080p", "1440p", "2160p", "best"):
        if not ffmpeg_available():
            raise DownloadError(FFMPEG_INSTALL_HINT)

    ydl_opts = build_ydl_opts(opts)
    base_hook = _make_hook(on_progress)

    def hook_with_cancel(d: dict) -> None:
        if cancel_event and cancel_event.is_set():
            raise yt_dlp.utils.DownloadError("Cancelled by user")
        base_hook(d)

    ydl_opts["progress_hooks"] = [hook_with_cancel]

    downloaded_path: list[Path] = []

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(opts.url, download=True)
            if info:
                filename = ydl.prepare_filename(info)
                downloaded_path.append(Path(filename))
    except yt_dlp.utils.DownloadError as exc:
        msg = str(exc)
        if "Cancelled" in msg:
            raise DownloadError("Download cancelled.") from exc
        raise DownloadError(msg) from exc
    except Exception as exc:
        raise DownloadError(str(exc)) from exc

    return downloaded_path[0] if downloaded_path else opts.output_dir
