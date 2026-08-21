"""Grid compositing and text overlay for thumbnail sheets, via Pillow."""
from typing import List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

Size = Tuple[int, int]

HEADER_BG = (20, 20, 20)
HEADER_FG = (230, 230, 230)
HEADER_PADDING = 8
HEADER_LINE_SPACING = 4

UNKNOWN_PLACEHOLDER = "unknown"


def format_duration(seconds: Optional[float]) -> str:
    """Format a duration in seconds as HH:MM:SS, or a placeholder if unknown."""
    if seconds is None:
        return UNKNOWN_PLACEHOLDER
    total = int(round(seconds))
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def build_detail_lines(
    file_name: str,
    duration_seconds: Optional[float],
    codec_name: Optional[str],
    width: Optional[int],
    height: Optional[int],
    file_hash: Optional[str],
) -> List[str]:
    """Build the header's text lines, substituting a placeholder for any
    field that could not be determined, so the sheet still renders with
    partial metadata rather than failing."""
    dimensions = f"{width}x{height}" if width and height else UNKNOWN_PLACEHOLDER
    return [
        f"File: {file_name}",
        f"Duration: {format_duration(duration_seconds)}   "
        f"Codec: {codec_name or UNKNOWN_PLACEHOLDER}   "
        f"Dimensions: {dimensions}",
        f"Hash: {file_hash or UNKNOWN_PLACEHOLDER}",
    ]


def _load_font(size: int) -> ImageFont.ImageFont:
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        # Older Pillow versions' load_default() takes no arguments.
        return ImageFont.load_default()


def render_header(width: int, lines: List[str], font_size: int = 16) -> Image.Image:
    """Render the sheet's file-detail text block as a standalone strip image."""
    font = _load_font(font_size)
    line_height = font_size + HEADER_LINE_SPACING
    header_height = HEADER_PADDING * 2 + line_height * len(lines)

    header = Image.new("RGB", (width, header_height), color=HEADER_BG)
    draw = ImageDraw.Draw(header)
    for i, line in enumerate(lines):
        y = HEADER_PADDING + i * line_height
        draw.text((HEADER_PADDING, y), line, fill=HEADER_FG, font=font)

    return header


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


LABEL_FONT_SIZE = 11
LABEL_PADDING = 3
LABEL_BG = (0, 0, 0, 160)  # semi-transparent black strip
LABEL_FG = (255, 255, 255)


def format_timestamp_label(seconds: float, show_hours: bool) -> str:
    """Format a per-thumbnail capture timestamp as MM:SS, or HH:MM:SS when
    show_hours is True (used when the source video's duration is >= 1 hour)."""
    total = int(round(seconds))
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    if show_hours:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def label_thumbnail(thumbnail: Image.Image, label_text: str) -> Image.Image:
    """Return a copy of thumbnail with a small timestamp label drawn in the
    bottom-left corner, over a thin semi-transparent strip for legibility."""
    font_size = min(LABEL_FONT_SIZE, max(8, thumbnail.height // 10))
    font = _load_font(font_size)

    labeled = thumbnail.convert("RGB").copy()
    overlay = Image.new("RGBA", labeled.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    bbox = draw.textbbox((0, 0), label_text, font=font)
    text_w, text_h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    strip_height = text_h + LABEL_PADDING * 2
    strip_width = min(labeled.width, text_w + LABEL_PADDING * 2)

    strip_top = labeled.height - strip_height
    draw.rectangle(
        [0, strip_top, strip_width, labeled.height], fill=LABEL_BG
    )
    draw.text(
        (LABEL_PADDING, strip_top + LABEL_PADDING),
        label_text,
        fill=LABEL_FG,
        font=font,
    )

    return Image.alpha_composite(labeled.convert("RGBA"), overlay).convert("RGB")


def compose_sheet(
    thumbnails: List[Image.Image],
    rows: int,
    columns: int,
    thumb_size: Size,
    file_name: str,
    duration_seconds: Optional[float],
    codec_name: Optional[str],
    video_width: Optional[int],
    video_height: Optional[int],
    file_hash: Optional[str],
) -> Image.Image:
    """Compose the full thumbnail sheet: detail header on top, grid below."""
    grid = compose_grid(thumbnails, rows, columns, thumb_size)
    lines = build_detail_lines(
        file_name, duration_seconds, codec_name, video_width, video_height, file_hash
    )
    header = render_header(grid.width, lines)

    sheet = Image.new("RGB", (grid.width, header.height + grid.height), color=HEADER_BG)
    sheet.paste(header, (0, 0))
    sheet.paste(grid, (0, header.height))
    return sheet
