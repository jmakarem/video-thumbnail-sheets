"""Per-video orchestration: discover -> probe -> sample -> extract -> hash -> compose -> write."""
import traceback
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from .discovery import discover_videos, sheet_output_path
from .extract import extract_frame_or_placeholder
from .hashing import hash_file
from .probe import ProbeError, probe_video
from .sampling import compute_sample_timestamps
from .sheet import compose_sheet, format_timestamp_label, label_thumbnail

HOUR_IN_SECONDS = 3600


@dataclass
class ProcessResult:
    video_path: Path
    status: str  # "written" | "skipped" | "failed"
    sheet_path: Optional[Path] = None
    error: Optional[str] = None


def process_video(
    video_path: Path,
    source_root: Path,
    dest_root: Path,
    rows: int,
    columns: int,
    thumb_size: tuple,
    overwrite: bool = False,
) -> ProcessResult:
    """Run the full pipeline for a single video.

    If the destination sheet already exists and overwrite is False (the
    default), the video is skipped without re-processing. Never raises: any
    failure is caught and returned as a "failed" ProcessResult so the
    caller can continue processing remaining videos.
    """
    out_path = sheet_output_path(source_root, video_path, dest_root)

    if out_path.exists() and not overwrite:
        return ProcessResult(video_path=video_path, status="skipped", sheet_path=out_path)

    try:
        info = probe_video(video_path)
        if info.duration_seconds is None and info.width is None and info.height is None:
            # ffprobe found nothing at all - the file is unreadable/corrupt
            # (as opposed to merely having an unrecognized codec, which is
            # handled gracefully below with a placeholder field), so treat
            # this video as a hard failure rather than emitting a
            # meaningless sheet of only placeholder frames.
            raise ProbeError(
                f"no metadata could be determined for {video_path.name}; "
                "file is likely corrupt or not a readable video"
            )

        cell_count = rows * columns
        duration = info.duration_seconds or 0.0
        timestamps = compute_sample_timestamps(duration, cell_count)
        show_hours = duration >= HOUR_IN_SECONDS

        thumbnails = []
        for ts in timestamps:
            frame = extract_frame_or_placeholder(video_path, ts, thumb_size)
            label = format_timestamp_label(ts, show_hours=show_hours)
            thumbnails.append(label_thumbnail(frame, label))

        file_hash = hash_file(video_path)

        sheet = compose_sheet(
            thumbnails,
            rows,
            columns,
            thumb_size,
            file_name=video_path.name,
            duration_seconds=info.duration_seconds,
            codec_name=info.codec_name,
            video_width=info.width,
            video_height=info.height,
            file_hash=file_hash,
        )

        out_path.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out_path, "JPEG", quality=90)

        return ProcessResult(video_path=video_path, status="written", sheet_path=out_path)
    except Exception as exc:  # noqa: BLE001 - intentional: isolate one file's failure
        return ProcessResult(
            video_path=video_path,
            status="failed",
            error=f"{exc.__class__.__name__}: {exc}\n{traceback.format_exc(limit=3)}",
        )


@dataclass
class RunSummary:
    results: List[ProcessResult]

    @property
    def written(self) -> List[ProcessResult]:
        return [r for r in self.results if r.status == "written"]

    @property
    def skipped(self) -> List[ProcessResult]:
        return [r for r in self.results if r.status == "skipped"]

    @property
    def failed(self) -> List[ProcessResult]:
        return [r for r in self.results if r.status == "failed"]


def summarize(results: List[ProcessResult]) -> RunSummary:
    return RunSummary(results=results)


def format_summary(summary: RunSummary) -> str:
    """Render a human-readable end-of-run summary with counts and, for any
    failures, the file name and reason."""
    lines = [
        "Run summary:",
        f"  written: {len(summary.written)}",
        f"  skipped (already existed): {len(summary.skipped)}",
        f"  failed: {len(summary.failed)}",
    ]
    if summary.failed:
        lines.append("Failures:")
        for result in summary.failed:
            reason = (result.error or "unknown error").splitlines()[0]
            lines.append(f"  - {result.video_path.name}: {reason}")
    return "\n".join(lines)


def run_pipeline(
    source_dir: Path,
    dest_dir: Path,
    rows: int,
    columns: int,
    thumb_size: tuple,
    overwrite: bool = False,
) -> List[ProcessResult]:
    """Process every discovered video under source_dir, continuing past
    individual failures, and return one ProcessResult per video."""
    return [
        process_video(video, source_dir, dest_dir, rows, columns, thumb_size, overwrite)
        for video in discover_videos(source_dir)
    ]
