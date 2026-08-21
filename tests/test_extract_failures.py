from pathlib import Path

from conftest import make_test_video, requires_ffmpeg
from PIL import Image

from video_thumbnail_sheets.extract import (
    FrameExtractionError,
    extract_frame_or_placeholder,
)


@requires_ffmpeg
def test_placeholder_used_when_extraction_fails(tmp_path, monkeypatch):
    def always_fail(video_path, timestamp_seconds):
        raise FrameExtractionError("simulated failure")

    monkeypatch.setattr("video_thumbnail_sheets.extract.extract_frame", always_fail)

    image = extract_frame_or_placeholder(Path("irrelevant.mp4"), 1.0, size=(320, 180))

    assert isinstance(image, Image.Image)
    assert image.size == (320, 180)


@requires_ffmpeg
def test_real_frame_returned_and_resized_when_extraction_succeeds(tmp_path):
    video = make_test_video(tmp_path / "video.mp4", duration=2.0, width=320, height=240)

    image = extract_frame_or_placeholder(video, timestamp_seconds=1.0, size=(160, 90))

    assert image.size == (160, 90)
