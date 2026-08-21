from conftest import make_test_video, requires_ffmpeg

from video_thumbnail_sheets.probe import probe_video


@requires_ffmpeg
def test_probe_known_duration_and_dimensions(tmp_path):
    video = make_test_video(tmp_path / "known.mp4", duration=4.0, width=640, height=360)

    info = probe_video(video)

    assert info.width == 640
    assert info.height == 360
    assert info.codec_name in ("h264", "libx264")
    assert info.duration_seconds is not None
    assert abs(info.duration_seconds - 4.0) < 0.5


@requires_ffmpeg
def test_probe_different_resolution(tmp_path):
    video = make_test_video(tmp_path / "small.mp4", duration=2.0, width=176, height=144)

    info = probe_video(video)

    assert info.width == 176
    assert info.height == 144
