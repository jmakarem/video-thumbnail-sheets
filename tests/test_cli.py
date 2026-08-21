import pytest

from video_thumbnail_sheets.cli import (
    DEFAULT_COLUMNS,
    DEFAULT_ROWS,
    DEFAULT_THUMB_HEIGHT,
    DEFAULT_THUMB_WIDTH,
    _validate_args,
    build_parser,
    main,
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


def test_validate_args_accepts_existing_source_dir(tmp_path):
    parser = build_parser()
    args = parser.parse_args(["--source", str(tmp_path), "--destination", str(tmp_path)])

    assert _validate_args(args) == []


def test_validate_args_rejects_nonexistent_source(tmp_path):
    parser = build_parser()
    missing = tmp_path / "does-not-exist"
    args = parser.parse_args(["--source", str(missing), "--destination", str(tmp_path)])

    errors = _validate_args(args)
    assert len(errors) == 1
    assert "does not exist" in errors[0]


def test_validate_args_rejects_source_that_is_a_file(tmp_path):
    parser = build_parser()
    a_file = tmp_path / "not-a-dir.txt"
    a_file.write_text("hi")
    args = parser.parse_args(["--source", str(a_file), "--destination", str(tmp_path)])

    errors = _validate_args(args)
    assert len(errors) == 1
    assert "not a directory" in errors[0]


@pytest.mark.parametrize("field", ["rows", "columns", "thumb_width", "thumb_height"])
def test_validate_args_rejects_non_positive_grid_values(tmp_path, field):
    parser = build_parser()
    flag = "--" + field.replace("_", "-")
    args = parser.parse_args(
        ["--source", str(tmp_path), "--destination", str(tmp_path), flag, "0"]
    )

    errors = _validate_args(args)
    assert len(errors) == 1
    assert flag in errors[0]


def test_main_reports_error_and_returns_nonzero_before_processing(tmp_path, capsys):
    missing_source = tmp_path / "nope"
    exit_code = main(
        ["--source", str(missing_source), "--destination", str(tmp_path / "dest")]
    )

    assert exit_code == 1
    stderr = capsys.readouterr().err
    assert "does not exist" in stderr
    assert not (tmp_path / "dest").exists()  # nothing was processed
