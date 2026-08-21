import pytest
from PIL import Image

from video_thumbnail_sheets.sheet import compose_grid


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
