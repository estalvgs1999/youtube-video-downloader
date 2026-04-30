from __future__ import annotations

import threading
from pathlib import Path

import flet as ft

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
from ytdl.ui import components as cmp
from ytdl.ui.theme import ERROR, ON_SURFACE_VARIANT, PRIMARY, SURFACE, SURFACE_VARIANT, build_theme

_VIDEO_QUALITIES = [q.value for q in VideoQuality]
_AUDIO_QUALITIES = [q.value for q in AudioQuality]
_VIDEO_FORMATS = [f.value for f in VideoFormat]
_AUDIO_CODECS = [c.value for c in AudioCodec]


async def main(page: ft.Page) -> None:
    page.title = "YouTube Downloader"
    page.theme = build_theme()
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = SURFACE
    page.padding = 0

    window = ft.Window(width=600, height=680, resizable=False)
    page.services.append(window)

    # ── state ──────────────────────────────────────────────────────────────
    current_kind: list[Kind] = [Kind.VIDEO]
    output_dir: list[Path] = [Path.home() / "Downloads"]
    cancel_event = threading.Event()

    # ── controls ───────────────────────────────────────────────────────────
    ffmpeg_warning = ft.Container(
        content=ft.Text(FFMPEG_INSTALL_HINT, color="white", size=12),
        bgcolor=ERROR,
        padding=ft.padding.all(10),
        border_radius=8,
        visible=not ffmpeg_available(),
    )

    url_tf = cmp.url_field()

    quality_dd = cmp.quality_dropdown(_VIDEO_QUALITIES, label="Quality")
    format_dd = cmp.quality_dropdown(_VIDEO_FORMATS, label="Format")

    def on_kind_change(e):
        selected = list(e.control.selected)[0]
        current_kind[0] = Kind.VIDEO if selected == "video" else Kind.AUDIO
        is_audio = current_kind[0] == Kind.AUDIO

        quality_dd.options = [
            ft.dropdown.Option(q) for q in (_AUDIO_QUALITIES if is_audio else _VIDEO_QUALITIES)
        ]
        quality_dd.value = _AUDIO_QUALITIES[0] if is_audio else _VIDEO_QUALITIES[0]
        quality_dd.label = "Bitrate" if is_audio else "Quality"

        format_dd.options = [
            ft.dropdown.Option(f) for f in (_AUDIO_CODECS if is_audio else _VIDEO_FORMATS)
        ]
        format_dd.value = _AUDIO_CODECS[0] if is_audio else _VIDEO_FORMATS[0]
        format_dd.label = "Codec" if is_audio else "Format"

        page.update()

    kind_seg = cmp.kind_toggle(on_kind_change)

    folder_label = ft.Text(
        str(output_dir[0]),
        color=ON_SURFACE_VARIANT,
        size=13,
        expand=True,
        overflow=ft.TextOverflow.ELLIPSIS,
    )

    file_picker = ft.FilePicker()
    page.services.append(file_picker)

    async def pick_folder(_):
        path = await file_picker.get_directory_path(dialog_title="Choose download folder")
        if path:
            output_dir[0] = Path(path)
            folder_label.value = path
            page.update()

    folder_row = cmp.folder_row(folder_label, pick_folder)

    progress_bar = ft.ProgressBar(
        value=0,
        color=PRIMARY,
        bgcolor=SURFACE_VARIANT,
        visible=False,
    )
    status_text = ft.Text("", color=ON_SURFACE_VARIANT, size=12, visible=False)

    def cancel_download(_):
        cancel_event.set()
        status_text.value = "Cancelling…"
        page.update()

    cancel_btn = ft.TextButton(
        content="Cancel",
        on_click=cancel_download,
        style=ft.ButtonStyle(color=ERROR),
        visible=False,
    )
    progress_section = cmp.progress_section(progress_bar, status_text, cancel_btn)

    dl_btn = cmp.download_button(None)

    def set_downloading(active: bool):
        dl_btn.disabled = active
        progress_bar.visible = active
        status_text.visible = active
        cancel_btn.visible = active
        if not active:
            progress_bar.value = 0
            status_text.value = ""

    def on_progress(evt: ProgressEvent):
        if evt.status == "downloading":
            progress_bar.value = evt.percent / 100
            parts = [evt.filename or "Downloading…"]
            if evt.speed:
                parts.append(evt.speed)
            if evt.eta:
                parts.append(f"ETA {evt.eta}")
            status_text.value = "  ".join(parts)
        elif evt.status == "finished":
            progress_bar.value = 1.0
            status_text.value = "Processing…"
        page.update()

    def _show_snack(message: str, bgcolor: str = "#1B5E20"):
        page.show_dialog(ft.SnackBar(content=ft.Text(message), bgcolor=bgcolor))

    def start_download(_):
        url = url_tf.value.strip() if url_tf.value else ""
        if not url:
            _show_snack("Please enter a YouTube URL.", bgcolor=ERROR)
            page.update()
            return

        if not ffmpeg_available():
            _show_snack("ffmpeg not found. See the warning above.", bgcolor=ERROR)
            page.update()
            return

        kind = current_kind[0]
        if kind == Kind.AUDIO:
            opts = DownloadOptions(
                url=url,
                kind=Kind.AUDIO,
                audio_quality=AudioQuality(quality_dd.value),
                audio_codec=AudioCodec(format_dd.value),
                output_dir=output_dir[0],
            )
        else:
            opts = DownloadOptions(
                url=url,
                kind=Kind.VIDEO,
                video_quality=VideoQuality(quality_dd.value),
                video_format=VideoFormat(format_dd.value),
                output_dir=output_dir[0],
            )

        cancel_event.clear()
        set_downloading(True)
        page.update()

        def run():
            try:
                result = download(opts, on_progress=on_progress, cancel_event=cancel_event)
                _show_snack(f"Saved: {result.name}")
            except DownloadError as exc:
                _show_snack(str(exc), bgcolor=ERROR)
            finally:
                set_downloading(False)
                page.update()

        page.run_thread(run)

    dl_btn.on_click = start_download

    # ── layout ─────────────────────────────────────────────────────────────
    card = ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.PLAY_CIRCLE_FILLED, color=PRIMARY, size=28),
                        ft.Text(
                            "YouTube Downloader",
                            size=20,
                            weight=ft.FontWeight.BOLD,
                            color="white",
                        ),
                    ],
                    spacing=10,
                ),
                ft.Divider(color=SURFACE_VARIANT),
                ffmpeg_warning,
                ft.Row([url_tf], spacing=0),
                ft.Row(
                    controls=[
                        ft.Text("Type:", color=ON_SURFACE_VARIANT, size=13, width=40),
                        kind_seg,
                    ],
                    spacing=12,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Row(
                    controls=[quality_dd, format_dd],
                    spacing=12,
                ),
                ft.Text("Destination folder", color=ON_SURFACE_VARIANT, size=12),
                folder_row,
                ft.Divider(color=SURFACE_VARIANT),
                ft.Row([dl_btn], spacing=0),
                progress_section,
            ],
            spacing=14,
        ),
        bgcolor=SURFACE_VARIANT,
        border_radius=14,
        padding=ft.padding.all(24),
        margin=ft.margin.symmetric(horizontal=24, vertical=24),
    )

    page.add(card)


def run() -> None:
    ft.run(main)
