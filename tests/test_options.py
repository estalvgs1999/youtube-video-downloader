from ytdl.core.options import (
    AudioCodec,
    AudioQuality,
    DownloadOptions,
    Kind,
    VideoFormat,
    VideoQuality,
    build_ydl_opts,
)


def test_video_defaults_to_mp4():
    opts = DownloadOptions(url="https://example.com", kind=Kind.VIDEO)
    ydl = build_ydl_opts(opts)
    assert ydl["merge_output_format"] == "mp4"
    assert "postprocessors" not in ydl


def test_video_mkv_format():
    opts = DownloadOptions(
        url="https://example.com", kind=Kind.VIDEO, video_format=VideoFormat.MKV
    )
    ydl = build_ydl_opts(opts)
    assert ydl["merge_output_format"] == "mkv"


def test_video_best_format():
    opts = DownloadOptions(
        url="https://example.com", kind=Kind.VIDEO, video_quality=VideoQuality.BEST
    )
    ydl = build_ydl_opts(opts)
    assert "bestvideo+bestaudio" in ydl["format"]


def test_video_1080p_format():
    opts = DownloadOptions(
        url="https://example.com", kind=Kind.VIDEO, video_quality=VideoQuality.P1080
    )
    ydl = build_ydl_opts(opts)
    assert "1080" in ydl["format"]


def test_audio_mp3_postprocessor():
    opts = DownloadOptions(
        url="https://example.com",
        kind=Kind.AUDIO,
        audio_quality=AudioQuality.K192,
        audio_codec=AudioCodec.MP3,
    )
    ydl = build_ydl_opts(opts)
    assert ydl["format"] == "bestaudio/best"
    pp = ydl["postprocessors"][0]
    assert pp["key"] == "FFmpegExtractAudio"
    assert pp["preferredcodec"] == "mp3"
    assert pp["preferredquality"] == "192"
    assert "merge_output_format" not in ydl


def test_audio_m4a_codec():
    opts = DownloadOptions(
        url="https://example.com", kind=Kind.AUDIO, audio_codec=AudioCodec.M4A
    )
    ydl = build_ydl_opts(opts)
    pp = ydl["postprocessors"][0]
    assert pp["preferredcodec"] == "m4a"


def test_audio_best_no_bitrate():
    opts = DownloadOptions(
        url="https://example.com", kind=Kind.AUDIO, audio_quality=AudioQuality.BEST
    )
    ydl = build_ydl_opts(opts)
    pp = ydl["postprocessors"][0]
    assert "preferredquality" not in pp


def test_output_template_uses_output_dir(tmp_path):
    opts = DownloadOptions(url="https://example.com", output_dir=tmp_path)
    ydl = build_ydl_opts(opts)
    assert str(tmp_path) in ydl["outtmpl"]
