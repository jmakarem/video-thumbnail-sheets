import pytest

from video_thumbnail_sheets.system_check import (
    MissingDependencyError,
    ensure_ffmpeg_available,
)


def test_passes_when_both_tools_present(monkeypatch):
    monkeypatch.setattr(
        "video_thumbnail_sheets.system_check.shutil.which",
        lambda exe: f"C:/fake/{exe}.exe",
    )
    ensure_ffmpeg_available()  # should not raise


def test_raises_clear_error_when_ffmpeg_missing(monkeypatch):
    def fake_which(exe):
        return None if exe == "ffmpeg" else f"C:/fake/{exe}.exe"

    monkeypatch.setattr("video_thumbnail_sheets.system_check.shutil.which", fake_which)

    with pytest.raises(MissingDependencyError) as exc_info:
        ensure_ffmpeg_available()

    message = str(exc_info.value)
    assert "ffmpeg" in message
    assert "winget install Gyan.FFmpeg" in message


def test_raises_when_both_missing(monkeypatch):
    monkeypatch.setattr(
        "video_thumbnail_sheets.system_check.shutil.which", lambda exe: None
    )

    with pytest.raises(MissingDependencyError) as exc_info:
        ensure_ffmpeg_available()

    message = str(exc_info.value)
    assert "ffmpeg" in message and "ffprobe" in message
