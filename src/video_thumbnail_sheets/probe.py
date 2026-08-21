"""ffprobe-based media metadata extraction."""
import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class VideoInfo:
    duration_seconds: Optional[float]
    codec_name: Optional[str]
    width: Optional[int]
    height: Optional[int]


class ProbeError(RuntimeError):
    """Raised when ffprobe cannot be run at all (not for unreadable media)."""


def probe_video(path: Path) -> VideoInfo:
    """Return duration, codec, and dimensions for a video file.

    Any field that cannot be determined (corrupt file, unrecognized codec,
    missing stream) is returned as None rather than raising, so callers can
    still render a sheet with partial metadata.
    """
    try:
        result = subprocess.run(
            [
                "ffprobe",
                "-v", "error",
                "-print_format", "json",
                "-show_format",
                "-show_streams",
                str(path),
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ProbeError(f"failed to run ffprobe: {exc}") from exc

    if result.returncode != 0 or not result.stdout.strip():
        return VideoInfo(duration_seconds=None, codec_name=None, width=None, height=None)

    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        return VideoInfo(duration_seconds=None, codec_name=None, width=None, height=None)

    duration_seconds = _extract_duration(data)
    codec_name, width, height = _extract_video_stream(data)

    return VideoInfo(
        duration_seconds=duration_seconds,
        codec_name=codec_name,
        width=width,
        height=height,
    )


def _extract_duration(data: dict) -> Optional[float]:
    format_duration = data.get("format", {}).get("duration")
    if format_duration is not None:
        try:
            return float(format_duration)
        except (TypeError, ValueError):
            pass
    return None


def _extract_video_stream(data: dict):
    for stream in data.get("streams", []):
        if stream.get("codec_type") == "video":
            codec_name = stream.get("codec_name")
            width = stream.get("width")
            height = stream.get("height")
            return codec_name, width, height
    return None, None, None
