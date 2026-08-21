from conftest import make_test_video, requires_ffmpeg
from PIL import Image

from video_thumbnail_sheets.extract import FrameExtractionError, extract_frame


@requires_ffmpeg
def test_extract_frame_returns_decodable_image(tmp_path):
    video = make_test_video(tmp_path / "video.mp4", duration=3.0, width=320, height=240)

    image = extract_frame(video, timestamp_seconds=1.5)

    assert isinstance(image, Image.Image)
    assert image.size == (320, 240)


@requires_ffmpeg
def test_extract_frame_near_start_and_end(tmp_path):
    # Timestamps are comfortably inside the video, not at the exact tail
    # edge - sampling.py's margin exists precisely to keep real requests
    # away from that unreliable boundary (see sampling.py, Decision 4).
    video = make_test_video(tmp_path / "video.mp4", duration=2.0, width=160, height=120)

    start_frame = extract_frame(video, timestamp_seconds=0.3)
    end_frame = extract_frame(video, timestamp_seconds=1.6)

    assert start_frame.size == (160, 120)
    assert end_frame.size == (160, 120)


@requires_ffmpeg
def test_extract_frame_from_nonexistent_file_raises(tmp_path):
    missing = tmp_path / "does-not-exist.mp4"

    try:
        extract_frame(missing, timestamp_seconds=1.0)
        assert False, "expected FrameExtractionError"
    except FrameExtractionError:
        pass
