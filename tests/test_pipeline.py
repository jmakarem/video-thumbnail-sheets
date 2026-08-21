from conftest import make_test_video, requires_ffmpeg

from video_thumbnail_sheets.pipeline import (
    format_summary,
    process_video,
    run_pipeline,
    summarize,
)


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


@requires_ffmpeg
def test_second_run_skips_existing_sheet_by_default(tmp_path):
    source = tmp_path / "source"
    dest = tmp_path / "dest"
    video = make_test_video(source / "movie.mp4", duration=1.5, width=160, height=120)

    first = process_video(video, source, dest, rows=1, columns=2, thumb_size=(80, 60))
    assert first.status == "written"
    first_mtime = first.sheet_path.stat().st_mtime

    second = process_video(video, source, dest, rows=1, columns=2, thumb_size=(80, 60))

    assert second.status == "skipped"
    assert second.sheet_path.stat().st_mtime == first_mtime  # not rewritten


@requires_ffmpeg
def test_overwrite_true_regenerates_existing_sheet(tmp_path):
    source = tmp_path / "source"
    dest = tmp_path / "dest"
    video = make_test_video(source / "movie.mp4", duration=1.5, width=160, height=120)

    first = process_video(video, source, dest, rows=1, columns=2, thumb_size=(80, 60))
    assert first.status == "written"

    second = process_video(
        video, source, dest, rows=1, columns=2, thumb_size=(80, 60), overwrite=True
    )

    assert second.status == "written"
    assert second.sheet_path.exists()


@requires_ffmpeg
def test_run_pipeline_reports_consistent_status_on_rerun(tmp_path):
    source = tmp_path / "source"
    dest = tmp_path / "dest"
    for i in range(3):
        make_test_video(source / f"video_{i}.mp4", duration=1.0, width=160, height=120)

    first_results = run_pipeline(source, dest, rows=1, columns=2, thumb_size=(80, 60))
    assert all(r.status == "written" for r in first_results)

    second_results = run_pipeline(source, dest, rows=1, columns=2, thumb_size=(80, 60))
    assert all(r.status == "skipped" for r in second_results)


@requires_ffmpeg
def test_summary_reflects_mixed_run_accurately(tmp_path):
    source = tmp_path / "source"
    dest = tmp_path / "dest"
    make_test_video(source / "good_a.mp4", duration=1.0, width=160, height=120)
    make_test_video(source / "good_b.mp4", duration=1.0, width=160, height=120)
    (source / "broken.mp4").write_bytes(b"")

    results = run_pipeline(source, dest, rows=1, columns=2, thumb_size=(80, 60))
    summary = summarize(results)

    assert len(summary.written) == 2
    assert len(summary.skipped) == 0
    assert len(summary.failed) == 1

    text = format_summary(summary)
    assert "written: 2" in text
    assert "skipped (already existed): 0" in text
    assert "failed: 1" in text
    assert "broken.mp4" in text  # failure reason names the file


@requires_ffmpeg
def test_summary_after_second_run_shows_skips(tmp_path):
    source = tmp_path / "source"
    dest = tmp_path / "dest"
    make_test_video(source / "video.mp4", duration=1.0, width=160, height=120)

    run_pipeline(source, dest, rows=1, columns=2, thumb_size=(80, 60))
    second_results = run_pipeline(source, dest, rows=1, columns=2, thumb_size=(80, 60))
    summary = summarize(second_results)

    text = format_summary(summary)
    assert "written: 0" in text
    assert "skipped (already existed): 1" in text
    assert "failed: 0" in text
