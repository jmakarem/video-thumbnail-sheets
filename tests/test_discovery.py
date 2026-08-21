from pathlib import Path

from video_thumbnail_sheets.discovery import (
    discover_videos,
    mirrored_destination_dir,
    sheet_output_path,
)


def _touch(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"")


def test_discovers_nested_and_top_level_videos(tmp_path):
    _touch(tmp_path / "top.mp4")
    _touch(tmp_path / "Shows" / "Season 1" / "episode.mkv")
    _touch(tmp_path / "Shows" / "Season 1" / "notes.txt")
    _touch(tmp_path / "Shows" / "poster.jpg")
    _touch(tmp_path / "readme.md")

    found = {p.relative_to(tmp_path) for p in discover_videos(tmp_path)}

    assert found == {
        Path("top.mp4"),
        Path("Shows/Season 1/episode.mkv"),
    }


def test_ignores_non_video_files(tmp_path):
    _touch(tmp_path / "document.pdf")
    _touch(tmp_path / "subtitles.srt")
    _touch(tmp_path / "cover.png")

    assert list(discover_videos(tmp_path)) == []


def test_empty_source_directory_yields_nothing(tmp_path):
    assert list(discover_videos(tmp_path)) == []


def test_mirrored_destination_dir_deeply_nested(tmp_path):
    source_root = tmp_path / "source"
    dest_root = tmp_path / "dest"
    video_path = source_root / "Shows" / "Season 1" / "episode.mp4"
    _touch(video_path)

    result = mirrored_destination_dir(source_root, video_path, dest_root)

    assert result == dest_root / "Shows" / "Season 1"


def test_mirrored_destination_dir_top_level_file(tmp_path):
    source_root = tmp_path / "source"
    dest_root = tmp_path / "dest"
    video_path = source_root / "top.mp4"
    _touch(video_path)

    result = mirrored_destination_dir(source_root, video_path, dest_root)

    assert result == dest_root


def test_sheet_output_path_standard_filename(tmp_path):
    source_root = tmp_path / "source"
    dest_root = tmp_path / "dest"
    video_path = source_root / "movie.mp4"
    _touch(video_path)

    result = sheet_output_path(source_root, video_path, dest_root)

    assert result == dest_root / "movie-thumbs.jpg"


def test_sheet_output_path_multi_dot_filename(tmp_path):
    source_root = tmp_path / "source"
    dest_root = tmp_path / "dest"
    video_path = source_root / "clip.final.v2.mkv"
    _touch(video_path)

    result = sheet_output_path(source_root, video_path, dest_root)

    assert result == dest_root / "clip.final.v2-thumbs.jpg"


def test_sheet_output_path_nested(tmp_path):
    source_root = tmp_path / "source"
    dest_root = tmp_path / "dest"
    video_path = source_root / "Shows" / "Season 1" / "episode.mp4"
    _touch(video_path)

    result = sheet_output_path(source_root, video_path, dest_root)

    assert result == dest_root / "Shows" / "Season 1" / "episode-thumbs.jpg"
