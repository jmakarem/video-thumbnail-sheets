from conftest import make_test_video, requires_ffmpeg

from video_thumbnail_sheets.pipeline import process_video, run_pipeline


@requires_ffmpeg
def test_process_video_writes_sheet_for_valid_video(tmp_path):
    source = tmp_path / "source"
    dest = tmp_path / "dest"
    video = make_test_video(source / "movie.mp4", duration=2.0, width=160, height=120)

    result = process_video(video, source, dest, rows=2, columns=2, thumb_size=(80, 60))

    assert result.status == "written"
    assert result.sheet_path == dest / "movie-thumbs.jpg"
    assert result.sheet_path.exists()


@requires_ffmpeg
def test_process_video_corrupt_file_reports_failure_without_raising(tmp_path):
    source = tmp_path / "source"
    dest = tmp_path / "dest"
    corrupt = source / "broken.mp4"
    corrupt.parent.mkdir(parents=True, exist_ok=True)
    corrupt.write_bytes(b"not a real video" * 50)

    result = process_video(corrupt, source, dest, rows=2, columns=2, thumb_size=(80, 60))

    # A file ffprobe can extract no metadata from at all is treated as a
    # hard failure (not a degraded sheet of only placeholder frames).
    assert result.status == "failed"
    assert result.error is not None
    assert not result.sheet_path or not result.sheet_path.exists()


@requires_ffmpeg
def test_run_pipeline_continues_past_one_failure_among_several(tmp_path):
    source = tmp_path / "source"
    dest = tmp_path / "dest"

    for i in range(5):
        make_test_video(source / f"good_{i}.mp4", duration=1.5, width=160, height=120)

    # A genuinely unreadable "file" - a directory-like empty stub won't work
    # since discovery only yields real files, so use a zero-byte file with a
    # video extension, which ffprobe cannot extract any stream info from.
    (source / "empty.mp4").write_bytes(b"")

    results = run_pipeline(source, dest, rows=1, columns=2, thumb_size=(80, 60))

    assert len(results) == 6
    written = [r for r in results if r.status == "written"]
    failed = [r for r in results if r.status == "failed"]
    # all 5 valid videos produced sheets, the 1 empty/corrupt file is
    # reported as a failure, and the run as a whole did not abort
    assert len(written) == 5
    assert len(failed) == 1
    assert failed[0].video_path.name == "empty.mp4"
    for r in written:
        assert r.sheet_path.exists()
