from conftest import requires_ffmpeg

from video_thumbnail_sheets.probe import probe_video


@requires_ffmpeg
def test_probe_truncated_garbage_file_returns_unknown_result(tmp_path):
    corrupt = tmp_path / "corrupt.mp4"
    corrupt.write_bytes(b"not a real video file, just garbage bytes" * 20)

    info = probe_video(corrupt)

    assert info.duration_seconds is None
    assert info.codec_name is None
    assert info.width is None
    assert info.height is None


@requires_ffmpeg
def test_probe_empty_file_returns_unknown_result(tmp_path):
    empty = tmp_path / "empty.mp4"
    empty.write_bytes(b"")

    info = probe_video(empty)

    assert info.duration_seconds is None
    assert info.codec_name is None
