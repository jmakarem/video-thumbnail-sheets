"""Recursive video discovery and destination path mirroring."""
from pathlib import Path
from typing import Iterator

VIDEO_EXTENSIONS = {
    ".mp4",
    ".mkv",
    ".avi",
    ".mov",
    ".webm",
    ".flv",
    ".wmv",
    ".m4v",
    ".mpg",
    ".mpeg",
    ".ts",
}


def discover_videos(source_dir: Path) -> Iterator[Path]:
    """Recursively yield video files under source_dir, at any depth.

    Files are matched by extension only (VIDEO_EXTENSIONS); non-video files
    are skipped silently.
    """
    for path in sorted(source_dir.rglob("*")):
        if path.is_file() and path.suffix.lower() in VIDEO_EXTENSIONS:
            yield path
