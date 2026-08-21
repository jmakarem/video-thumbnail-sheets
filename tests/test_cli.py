import pytest

from video_thumbnail_sheets.cli import (
    DEFAULT_COLUMNS,
    DEFAULT_ROWS,
    DEFAULT_THUMB_HEIGHT,
    DEFAULT_THUMB_WIDTH,
    build_parser,
)


def test_help_lists_all_options_with_defaults(capsys):
    parser = build_parser()

    with pytest.raises(SystemExit):
        parser.parse_args(["--help"])

    help_text = capsys.readouterr().out
    for option in (
        "--source",
        "--destination",
        "--rows",
        "--columns",
        "--thumb-width",
        "--thumb-height",
        "--overwrite",
    ):
        assert option in help_text

    assert str(DEFAULT_ROWS) in help_text
    assert str(DEFAULT_COLUMNS) in help_text
    assert str(DEFAULT_THUMB_WIDTH) in help_text
    assert str(DEFAULT_THUMB_HEIGHT) in help_text


def test_defaults_applied_when_not_specified(tmp_path):
    parser = build_parser()
    args = parser.parse_args(["--source", str(tmp_path), "--destination", str(tmp_path)])

    assert args.rows == DEFAULT_ROWS
    assert args.columns == DEFAULT_COLUMNS
    assert args.thumb_width == DEFAULT_THUMB_WIDTH
    assert args.thumb_height == DEFAULT_THUMB_HEIGHT
    assert args.overwrite is False


def test_custom_grid_options_parsed(tmp_path):
    parser = build_parser()
    args = parser.parse_args(
        [
            "--source", str(tmp_path),
            "--destination", str(tmp_path),
            "--rows", "3",
            "--columns", "5",
            "--thumb-width", "200",
            "--thumb-height", "100",
            "--overwrite",
        ]
    )

    assert (args.rows, args.columns) == (3, 5)
    assert (args.thumb_width, args.thumb_height) == (200, 100)
    assert args.overwrite is True


def test_missing_required_arguments_exits_nonzero():
    parser = build_parser()
    with pytest.raises(SystemExit):
        parser.parse_args([])
