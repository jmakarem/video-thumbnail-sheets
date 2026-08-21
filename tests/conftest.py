"""Shared pytest fixtures: synthetic test videos generated via ffmpeg."""
import shutil
import subprocess
from pathlib import Path

import pytest

FFMPEG_AVAILABLE = shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None

requires_ffmpeg = pytest.mark.skipif(
    not FFMPEG_AVAILABLE, reason="ffmpeg/ffprobe not found on PATH"
)


def make_test_video(
    path: Path,
    duration: float = 2.0,
    width: int = 320,
    height: int = 240,
    fps: int = 5,
    codec: str = "libx264",
) -> Path:
    """Generate a small synthetic video file at path using ffmpeg's lavfi testsrc."""
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f", "lavfi",
            "-i", f"testsrc=duration={duration}:size={width}x{height}:rate={fps}",
            "-c:v", codec,
            "-pix_fmt", "yuv420p",
            str(path),
        ],
        capture_output=True,
        check=True,
        timeout=60,
    )
    return path


@pytest.fixture
def sample_video(tmp_path):
    """A single small, valid synthetic video with known duration/size."""
    return make_test_video(tmp_path / "sample.mp4", duration=3.0, width=320, height=240)
