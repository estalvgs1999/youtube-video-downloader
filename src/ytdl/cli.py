from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.progress import BarColumn, Progress, SpinnerColumn, TextColumn, TimeElapsedColumn

from ytdl.core.downloader import DownloadError, ProgressEvent, download
from ytdl.core.ffmpeg_check import FFMPEG_INSTALL_HINT, ffmpeg_available
from ytdl.core.options import (
    AudioCodec,
    AudioQuality,
    DownloadOptions,
    Kind,
    VideoFormat,
    VideoQuality,
)

app = typer.Typer(add_completion=False, help="YouTube video/audio downloader.")
console = Console()

_VIDEO_QUALITY_CHOICES = [q.value for q in VideoQuality]
_AUDIO_QUALITY_CHOICES = [q.value for q in AudioQuality]
_VIDEO_FORMAT_CHOICES = [f.value for f in VideoFormat]
_AUDIO_CODEC_CHOICES = [c.value for c in AudioCodec]


@app.command()
def main(
    url: str = typer.Argument(..., help="YouTube video URL."),
    audio: bool = typer.Option(False, "--audio", "-a", help="Download audio only."),
    quality: str = typer.Option(
        "best",
        "--quality",
        "-q",
        help=(
            f"Video quality: {_VIDEO_QUALITY_CHOICES}  |  "
            f"Audio bitrate: {_AUDIO_QUALITY_CHOICES}"
        ),
    ),
    fmt: str = typer.Option(
        None,
        "--format",
        "-f",
        help=(
            f"Video container: {_VIDEO_FORMAT_CHOICES}  |  "
            f"Audio codec: {_AUDIO_CODEC_CHOICES}  (default: mp4 / mp3)"
        ),
    ),
    out: Path | None = typer.Option(
        None,
        "--out",
        "-o",
        help="Output directory (default: ~/Downloads).",
    ),
) -> None:
    kind = Kind.AUDIO if audio else Kind.VIDEO
    output_dir = out or Path.home() / "Downloads"

    if kind == Kind.AUDIO:
        try:
            audio_q = AudioQuality(quality)
        except ValueError:
            console.print(
                f"[red]Invalid audio bitrate '{quality}'. "
                f"Choose from: {_AUDIO_QUALITY_CHOICES}[/red]"
            )
            raise typer.Exit(2)
        resolved_fmt = fmt or "mp3"
        try:
            audio_codec = AudioCodec(resolved_fmt)
        except ValueError:
            console.print(
                f"[red]Invalid audio codec '{resolved_fmt}'. "
                f"Choose from: {_AUDIO_CODEC_CHOICES}[/red]"
            )
            raise typer.Exit(2)
        opts = DownloadOptions(
            url=url,
            kind=kind,
            audio_quality=audio_q,
            audio_codec=audio_codec,
            output_dir=output_dir,
        )
    else:
        try:
            video_q = VideoQuality(quality)
        except ValueError:
            console.print(
                f"[red]Invalid video quality '{quality}'. "
                f"Choose from: {_VIDEO_QUALITY_CHOICES}[/red]"
            )
            raise typer.Exit(2)
        resolved_fmt = fmt or "mp4"
        try:
            video_fmt = VideoFormat(resolved_fmt)
        except ValueError:
            console.print(
                f"[red]Invalid video format '{resolved_fmt}'. "
                f"Choose from: {_VIDEO_FORMAT_CHOICES}[/red]"
            )
            raise typer.Exit(2)
        opts = DownloadOptions(
            url=url,
            kind=kind,
            video_quality=video_q,
            video_format=video_fmt,
            output_dir=output_dir,
        )

    if not ffmpeg_available():
        console.print(f"[red bold]Error:[/red bold] {FFMPEG_INSTALL_HINT}")
        raise typer.Exit(1)

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TimeElapsedColumn(),
        console=console,
        transient=True,
    ) as progress:
        task = progress.add_task("Starting…", total=100)
        error: list[str] = []

        def on_progress(evt: ProgressEvent) -> None:
            if evt.status == "downloading":
                desc = evt.filename or "Downloading"
                if evt.speed:
                    desc += f"  {evt.speed}"
                progress.update(task, completed=evt.percent, description=desc)
            elif evt.status == "finished":
                progress.update(task, completed=100, description="Processing…")

        try:
            result = download(opts, on_progress=on_progress)
        except DownloadError as exc:
            error.append(str(exc))

    if error:
        console.print(f"[red bold]Download failed:[/red bold] {error[0]}")
        raise typer.Exit(1)

    console.print(f"[green]Done![/green] Saved to [bold]{result}[/bold]")
