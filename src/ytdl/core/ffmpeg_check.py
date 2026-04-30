import shutil


def ffmpeg_available() -> bool:
    return shutil.which("ffmpeg") is not None


FFMPEG_INSTALL_HINT = (
    "ffmpeg is not installed or not on PATH.\n"
    "  macOS:   brew install ffmpeg\n"
    "  Ubuntu:  sudo apt install ffmpeg\n"
    "  Windows: https://ffmpeg.org/download.html"
)
