"""Grid compositing and text overlay for thumbnail sheets, via Pillow."""
from typing import List, Tuple

from PIL import Image

Size = Tuple[int, int]


def compose_grid(
    thumbnails: List[Image.Image], rows: int, columns: int, thumb_size: Size
) -> Image.Image:
    """Paste thumbnails into a rows x columns grid.

    Each cell is exactly thumb_size; thumbnails not already at that size are
    resized to fit. The returned image's dimensions are exactly
    (columns * thumb_width, rows * thumb_height) - no header/margin here.
    """
    if len(thumbnails) != rows * columns:
        raise ValueError(
            f"expected {rows * columns} thumbnails for a {rows}x{columns} grid, "
            f"got {len(thumbnails)}"
        )

    thumb_w, thumb_h = thumb_size
    grid = Image.new("RGB", (columns * thumb_w, rows * thumb_h), color=(0, 0, 0))

    for index, thumb in enumerate(thumbnails):
        if thumb.size != thumb_size:
            thumb = thumb.resize(thumb_size)
        row, col = divmod(index, columns)
        grid.paste(thumb, (col * thumb_w, row * thumb_h))

    return grid
