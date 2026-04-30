import flet as ft

PRIMARY = "#B00020"
PRIMARY_DARK = "#7B0015"
SURFACE = "#121212"
SURFACE_VARIANT = "#1E1E1E"
ON_SURFACE = "#FFFFFF"
ON_SURFACE_VARIANT = "#BBBBBB"
ERROR = "#CF6679"


def build_theme() -> ft.Theme:
    return ft.Theme(
        color_scheme_seed=ft.Colors.RED,
        use_material3=True,
        color_scheme=ft.ColorScheme(
            primary=PRIMARY,
            on_primary=ON_SURFACE,
            secondary=PRIMARY_DARK,
            on_secondary=ON_SURFACE,
            surface=SURFACE,
            on_surface=ON_SURFACE,
            error=ERROR,
        ),
    )
