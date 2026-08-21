"""Single-frame extraction from a video at a given timestamp, via FFmpeg."""
import io
import subprocess
from pathlib import Path

from PIL import Image


class FrameExtractionError(RuntimeError):
    """Raised when a frame cannot be extracted at the requested timestamp."""


def extract_frame(video_path: Path, timestamp_seconds: float) -> Image.Image:
    """Extract a single decoded frame at timestamp_seconds as a PIL Image.

    Seeks with ffmpeg and pipes a single PNG frame to stdout (no temp files).
    Raises FrameExtractionError if ffmpeg fails or produces no usable frame.
    """
    try:
        result = subprocess.run(
            [
                "ffmpeg",
                "-ss", f"{timestamp_seconds:.3f}",
                "-i", str(video_path),
                "-frames:v", "1",
                "-f", "image2pipe",
                "-vcodec", "png",
                "-loglevel", "error",
                "-",
            ],
            capture_output=True,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise FrameExtractionError(
            f"failed to run ffmpeg for {video_path} at {timestamp_seconds}s: {exc}"
        ) from exc

    if result.returncode != 0 or not result.stdout:
        raise FrameExtractionError(
            f"ffmpeg produced no frame for {video_path} at {timestamp_seconds}s"
        )

    try:
        image = Image.open(io.BytesIO(result.stdout))
        image.load()
    except Exception as exc:  # Pillow raises various error types for bad image data
        raise FrameExtractionError(
            f"extracted data for {video_path} at {timestamp_seconds}s is not a decodable image"
        ) from exc

    return image


def extract_frame_or_placeholder(
    video_path: Path, timestamp_seconds: float, size: tuple
) -> Image.Image:
    """Like extract_frame, but never raises.

    Returns a solid-color placeholder image at the requested size if the
    real frame cannot be extracted, so one failed cell does not prevent the
    rest of a thumbnail sheet from being composed.
    """
    try:
        image = extract_frame(video_path, timestamp_seconds)
        return image.resize(size) if image.size != size else image
    except FrameExtractionError:
        return Image.new("RGB", size, color=(60, 60, 60))
