"""Command-line entry point for video-thumbnail-sheets."""
import argparse
import sys

from .system_check import MissingDependencyError, ensure_ffmpeg_available


def build_parser() -> argparse.ArgumentParser:
    return argparse.ArgumentParser(
        prog="video-thumbnail-sheets",
        description=(
            "Recursively scan a directory of videos and generate a "
            "thumbnail-sheet JPEG for each one."
        ),
    )


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    parser.parse_args(argv)

    try:
        ensure_ffmpeg_available()
    except MissingDependencyError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print("video-thumbnail-sheets: CLI arguments not yet implemented.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
