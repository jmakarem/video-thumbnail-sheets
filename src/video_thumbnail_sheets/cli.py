"""Command-line entry point for video-thumbnail-sheets."""
import argparse
import sys
from pathlib import Path

from .pipeline import format_summary, run_pipeline, summarize
from .system_check import MissingDependencyError, ensure_ffmpeg_available


def print_progress(video_path: Path, stage: str) -> None:
    """Default progress_callback: print "<file>: <stage>" to stdout,
    flushed immediately so it's visible right away (Windows console output
    can otherwise appear to lag behind a long-running stage)."""
    print(f"{video_path.name}: {stage}", flush=True)

DEFAULT_ROWS = 4
DEFAULT_COLUMNS = 4
DEFAULT_THUMB_WIDTH = 320
DEFAULT_THUMB_HEIGHT = 180


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="video-thumbnail-sheets",
        description=(
            "Recursively scan a directory of videos and generate a "
            "thumbnail-sheet JPEG for each one."
        ),
    )
    parser.add_argument(
        "--source", required=True, type=Path, help="Source directory to scan for videos."
    )
    parser.add_argument(
        "--destination",
        required=True,
        type=Path,
        help="Destination directory for generated sheets (structure is mirrored from --source).",
    )
    parser.add_argument(
        "--rows",
        type=int,
        default=DEFAULT_ROWS,
        help=f"Number of thumbnail rows per sheet (default: {DEFAULT_ROWS}).",
    )
    parser.add_argument(
        "--columns",
        type=int,
        default=DEFAULT_COLUMNS,
        help=f"Number of thumbnail columns per sheet (default: {DEFAULT_COLUMNS}).",
    )
    parser.add_argument(
        "--thumb-width",
        type=int,
        default=DEFAULT_THUMB_WIDTH,
        help=f"Width in pixels of each individual thumbnail (default: {DEFAULT_THUMB_WIDTH}).",
    )
    parser.add_argument(
        "--thumb-height",
        type=int,
        default=DEFAULT_THUMB_HEIGHT,
        help=f"Height in pixels of each individual thumbnail (default: {DEFAULT_THUMB_HEIGHT}).",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Regenerate sheets even if the destination file already exists "
        "(default: skip files whose sheet already exists).",
    )
    return parser


def _validate_args(args: argparse.Namespace) -> list:
    """Return a list of human-readable validation error messages (empty if none)."""
    errors = []

    if not args.source.exists():
        errors.append(f"--source path does not exist: {args.source}")
    elif not args.source.is_dir():
        errors.append(f"--source is not a directory: {args.source}")

    for name, value in (
        ("--rows", args.rows),
        ("--columns", args.columns),
        ("--thumb-width", args.thumb_width),
        ("--thumb-height", args.thumb_height),
    ):
        if value <= 0:
            errors.append(f"{name} must be a positive integer, got {value}")

    return errors


def main(argv: list = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        ensure_ffmpeg_available()
    except MissingDependencyError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    errors = _validate_args(args)
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1

    results = run_pipeline(
        source_dir=args.source,
        dest_dir=args.destination,
        rows=args.rows,
        columns=args.columns,
        thumb_size=(args.thumb_width, args.thumb_height),
        overwrite=args.overwrite,
        progress_callback=print_progress,
    )
    summary = summarize(results)
    print(format_summary(summary))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
