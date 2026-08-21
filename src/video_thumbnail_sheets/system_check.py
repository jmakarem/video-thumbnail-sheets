"""Startup checks for required external tools."""
import shutil


class MissingDependencyError(RuntimeError):
    """Raised when a required external executable is not on PATH."""


def ensure_ffmpeg_available() -> None:
    """Verify ffmpeg and ffprobe are reachable on PATH.

    Raises MissingDependencyError with install guidance if either is missing,
    so the tool fails fast at startup instead of partway through a batch run.
    """
    missing = [exe for exe in ("ffmpeg", "ffprobe") if shutil.which(exe) is None]
    if missing:
        raise MissingDependencyError(
            "Required executable(s) not found on PATH: "
            + ", ".join(missing)
            + ".\n"
            "video-thumbnail-sheets needs FFmpeg (ffmpeg and ffprobe) installed "
            "and available on PATH.\n"
            "On Windows, install it with: winget install Gyan.FFmpeg\n"
            "or download a build from https://www.gyan.dev/ffmpeg/builds/ "
            "and add its bin/ directory to PATH."
        )
