"""Reusable UI widgets for the downloader form."""

from __future__ import annotations

import flet as ft

from ytdl.ui.theme import ON_SURFACE_VARIANT, PRIMARY, SURFACE_VARIANT


def url_field() -> ft.TextField:
    return ft.TextField(
        label="YouTube URL",
        hint_text="https://www.youtube.com/watch?v=...",
        prefix_icon=ft.Icons.LINK,
        border_color=PRIMARY,
        focused_border_color=PRIMARY,
        cursor_color=PRIMARY,
        color="white",
        expand=True,
    )


def kind_toggle(on_change) -> ft.SegmentedButton:
    return ft.SegmentedButton(
        selected=["video"],
        segments=[
            ft.Segment(value="video", label=ft.Text("Video"), icon=ft.Icon(ft.Icons.VIDEOCAM)),
            ft.Segment(value="audio", label=ft.Text("Audio"), icon=ft.Icon(ft.Icons.MUSIC_NOTE)),
        ],
        on_change=on_change,
        style=ft.ButtonStyle(color={"selected": "white"}, bgcolor={"selected": PRIMARY}),
    )


def quality_dropdown(options: list[str], label: str = "Quality") -> ft.Dropdown:
    return ft.Dropdown(
        label=label,
        value=options[0],
        options=[ft.dropdown.Option(o) for o in options],
        border_color=PRIMARY,
        focused_border_color=PRIMARY,
        color="white",
        expand=True,
    )


def folder_row(path_text: ft.Text, on_pick) -> ft.Row:
    return ft.Row(
        controls=[
            ft.Icon(ft.Icons.FOLDER_OPEN, color=ON_SURFACE_VARIANT),
            path_text,
            ft.OutlinedButton(
                content="Browse…",
                icon=ft.Icons.FOLDER,
                on_click=on_pick,
                style=ft.ButtonStyle(color=PRIMARY, side=ft.BorderSide(color=PRIMARY)),
            ),
        ],
        spacing=8,
    )


def download_button(on_click) -> ft.FilledButton:
    return ft.FilledButton(
        content="Download",
        icon=ft.Icons.DOWNLOAD,
        on_click=on_click,
        style=ft.ButtonStyle(
            bgcolor={ft.ControlState.DEFAULT: PRIMARY, ft.ControlState.DISABLED: SURFACE_VARIANT},
            color={ft.ControlState.DEFAULT: "white", ft.ControlState.DISABLED: ON_SURFACE_VARIANT},
        ),
        expand=True,
    )


def progress_section(
    bar: ft.ProgressBar, status_text: ft.Text, cancel_btn: ft.TextButton
) -> ft.Column:
    return ft.Column(
        controls=[bar, ft.Row([status_text, ft.Container(expand=True), cancel_btn])],
        spacing=4,
    )
