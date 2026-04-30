from unittest.mock import patch

from typer.testing import CliRunner

from ytdl.cli import app
from ytdl.core.downloader import DownloadError

runner = CliRunner()


def _fake_download(opts, on_progress=None, cancel_event=None):
    return opts.output_dir / "test_video.mp4"


def test_cli_video_download(tmp_path):
    with (
        patch("ytdl.cli.ffmpeg_available", return_value=True),
        patch("ytdl.cli.download", side_effect=_fake_download),
    ):
        result = runner.invoke(app, ["https://youtu.be/test", "--out", str(tmp_path)])
    assert result.exit_code == 0
    assert "Done!" in result.output


def test_cli_video_format_mkv(tmp_path):
    with (
        patch("ytdl.cli.ffmpeg_available", return_value=True),
        patch("ytdl.cli.download", side_effect=_fake_download),
    ):
        result = runner.invoke(
            app, ["https://youtu.be/test", "--format", "mkv", "--out", str(tmp_path)]
        )
    assert result.exit_code == 0


def test_cli_audio_flag(tmp_path):
    with (
        patch("ytdl.cli.ffmpeg_available", return_value=True),
        patch("ytdl.cli.download", side_effect=_fake_download),
    ):
        result = runner.invoke(app, ["https://youtu.be/test", "--audio", "--out", str(tmp_path)])
    assert result.exit_code == 0


def test_cli_audio_codec(tmp_path):
    with (
        patch("ytdl.cli.ffmpeg_available", return_value=True),
        patch("ytdl.cli.download", side_effect=_fake_download),
    ):
        result = runner.invoke(
            app,
            ["https://youtu.be/test", "--audio", "--format", "m4a", "--out", str(tmp_path)],
        )
    assert result.exit_code == 0


def test_cli_invalid_quality_exits_2():
    with patch("ytdl.cli.ffmpeg_available", return_value=True):
        result = runner.invoke(app, ["https://youtu.be/test", "--quality", "9999p"])
    assert result.exit_code == 2


def test_cli_invalid_format_exits_2(tmp_path):
    with patch("ytdl.cli.ffmpeg_available", return_value=True):
        result = runner.invoke(app, ["https://youtu.be/test", "--format", "avi"])
    assert result.exit_code == 2


def test_cli_download_error_exits_1(tmp_path):
    with (
        patch("ytdl.cli.ffmpeg_available", return_value=True),
        patch("ytdl.cli.download", side_effect=DownloadError("Network error")),
    ):
        result = runner.invoke(app, ["https://youtu.be/test", "--out", str(tmp_path)])
    assert result.exit_code == 1
    assert "Download failed" in result.output


def test_cli_no_ffmpeg_exits_1():
    with patch("ytdl.cli.ffmpeg_available", return_value=False):
        result = runner.invoke(app, ["https://youtu.be/test"])
    assert result.exit_code == 1
    assert "ffmpeg" in result.output.lower()
