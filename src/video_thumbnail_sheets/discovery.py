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


def mirrored_destination_dir(source_root: Path, video_path: Path, dest_root: Path) -> Path:
    """Compute the destination directory that mirrors video_path's location.

    video_path's parent directory, relative to source_root, is re-created
    under dest_root. The returned directory is not created on disk here.
    """
    relative_dir = video_path.parent.resolve().relative_to(source_root.resolve())
    return dest_root / relative_dir


def sheet_output_path(source_root: Path, video_path: Path, dest_root: Path) -> Path:
    """Compute the full destination sheet path for a source video.

    Only the video's last extension is stripped before appending
    "-thumbs.jpg", and the mirrored destination directory (see
    mirrored_destination_dir) is used as the parent.
    """
    dest_dir = mirrored_destination_dir(source_root, video_path, dest_root)
    return dest_dir / f"{video_path.stem}-thumbs.jpg"
