import pytest

from video_thumbnail_sheets.sampling import compute_sample_timestamps


def test_returns_requested_count():
    timestamps = compute_sample_timestamps(duration=3600.0, count=6)
    assert len(timestamps) == 6


def test_timestamps_are_evenly_spaced_and_ascending():
    timestamps = compute_sample_timestamps(duration=3600.0, count=6)
    diffs = [b - a for a, b in zip(timestamps, timestamps[1:])]
    assert all(d == pytest.approx(diffs[0], rel=1e-6) for d in diffs)
    assert timestamps == sorted(timestamps)


def test_timestamps_stay_within_duration():
    timestamps = compute_sample_timestamps(duration=3600.0, count=6)
    assert all(0 <= t <= 3600.0 for t in timestamps)


def test_margin_trims_start_and_end_for_long_video():
    timestamps = compute_sample_timestamps(duration=3600.0, count=6, margin_fraction=0.05, max_margin=2.0)
    # margin is capped at max_margin=2.0s for a long video
    assert timestamps[0] == pytest.approx(2.0, abs=0.01)
    assert timestamps[-1] == pytest.approx(3598.0, abs=0.01)


def test_short_video_still_yields_full_grid():
    timestamps = compute_sample_timestamps(duration=1.0, count=6)
    assert len(timestamps) == 6
    assert all(0 <= t <= 1.0 for t in timestamps)


def test_oversized_margin_fraction_falls_back_to_full_range():
    # with an (intentionally extreme) margin_fraction that would consume more
    # than the whole duration, the margin is dropped rather than producing
    # an invalid (empty or reversed) sampling range
    timestamps = compute_sample_timestamps(duration=1.0, count=4, margin_fraction=0.9)
    assert len(timestamps) == 4
    assert timestamps[0] == pytest.approx(0.0, abs=1e-6)
    assert timestamps[-1] == pytest.approx(1.0, abs=1e-6)


def test_single_cell_grid_returns_midpoint():
    timestamps = compute_sample_timestamps(duration=100.0, count=1)
    assert len(timestamps) == 1
    assert 0 < timestamps[0] < 100.0


def test_zero_count_returns_empty_list():
    assert compute_sample_timestamps(duration=100.0, count=0) == []


def test_zero_duration_returns_zeros():
    timestamps = compute_sample_timestamps(duration=0.0, count=3)
    assert timestamps == [0.0, 0.0, 0.0]
