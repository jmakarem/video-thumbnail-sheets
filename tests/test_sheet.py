import pytest
from PIL import Image, ImageChops

from video_thumbnail_sheets.sheet import (
    build_detail_lines,
    compose_grid,
    compose_sheet,
    format_duration,
    render_header,
)


def _solid(color, size=(64, 48)):
    return Image.new("RGB", size, color=color)


def test_compose_grid_dimensions_match_configuration():
    thumbs = [_solid((i, i, i)) for i in range(12)]

    grid = compose_grid(thumbs, rows=3, columns=4, thumb_size=(64, 48))

    assert grid.size == (4 * 64, 3 * 48)


def test_compose_grid_places_thumbnails_in_row_major_order():
    thumbs = [
        _solid((255, 0, 0)),
        _solid((0, 255, 0)),
        _solid((0, 0, 255)),
        _solid((255, 255, 0)),
    ]

    grid = compose_grid(thumbs, rows=2, columns=2, thumb_size=(10, 10))

    assert grid.getpixel((1, 1)) == (255, 0, 0)
    assert grid.getpixel((11, 1)) == (0, 255, 0)
    assert grid.getpixel((1, 11)) == (0, 0, 255)
    assert grid.getpixel((11, 11)) == (255, 255, 0)


def test_compose_grid_resizes_mismatched_thumbnails():
    thumbs = [_solid((10, 10, 10), size=(200, 200)) for _ in range(2)]

    grid = compose_grid(thumbs, rows=1, columns=2, thumb_size=(50, 30))

    assert grid.size == (100, 30)


def test_compose_grid_rejects_wrong_thumbnail_count():
    thumbs = [_solid((1, 1, 1)) for _ in range(5)]

    with pytest.raises(ValueError):
        compose_grid(thumbs, rows=2, columns=3, thumb_size=(10, 10))


def test_format_duration_known_value():
    assert format_duration(3725) == "01:02:05"


def test_format_duration_unknown_value():
    assert format_duration(None) == "unknown"


def test_build_detail_lines_all_fields_present():
    lines = build_detail_lines(
        file_name="movie.mp4",
        duration_seconds=125.0,
        codec_name="h264",
        width=1920,
        height=1080,
        file_hash="abc123",
    )
    joined = "\n".join(lines)
    assert "movie.mp4" in joined
    assert "00:02:05" in joined
    assert "h264" in joined
    assert "1920x1080" in joined
    assert "abc123" in joined


def test_build_detail_lines_missing_codec_shows_placeholder():
    lines = build_detail_lines(
        file_name="movie.mp4",
        duration_seconds=60.0,
        codec_name=None,
        width=640,
        height=480,
        file_hash="deadbeef",
    )
    joined = "\n".join(lines)
    assert "unknown" in joined
    assert "movie.mp4" in joined  # other fields still present


def test_build_detail_lines_all_fields_missing_still_produces_lines():
    lines = build_detail_lines(
        file_name="movie.mp4",
        duration_seconds=None,
        codec_name=None,
        width=None,
        height=None,
        file_hash=None,
    )
    assert len(lines) == 3
    assert "movie.mp4" in lines[0]


def test_render_header_contains_visible_text_pixels():
    lines = ["File: movie.mp4", "Duration: 00:01:00   Codec: h264   Dimensions: 640x480"]
    header = render_header(width=640, lines=lines)

    assert header.width == 640
    background = Image.new("RGB", header.size, color=header.getpixel((0, 0)))
    diff_bbox = ImageChops.difference(header, background).getbbox()
    assert diff_bbox is not None  # text was actually drawn, not a blank strip


def test_compose_sheet_dimensions_are_header_plus_grid():
    thumbs = [_solid((5, 5, 5)) for _ in range(6)]

    sheet = compose_sheet(
        thumbs,
        rows=2,
        columns=3,
        thumb_size=(64, 48),
        file_name="clip.mkv",
        duration_seconds=42.0,
        codec_name="vp9",
        video_width=1280,
        video_height=720,
        file_hash="cafef00d",
    )

    grid_width = 3 * 64
    grid_height = 2 * 48
    assert sheet.width == grid_width
    assert sheet.height > grid_height  # header adds extra height on top


def test_compose_sheet_with_missing_metadata_still_renders():
    thumbs = [_solid((5, 5, 5)) for _ in range(4)]

    sheet = compose_sheet(
        thumbs,
        rows=2,
        columns=2,
        thumb_size=(32, 24),
        file_name="mystery.avi",
        duration_seconds=None,
        codec_name=None,
        video_width=None,
        video_height=None,
        file_hash="somehash",
    )

    assert sheet.width == 2 * 32
    assert sheet.height > 2 * 24
