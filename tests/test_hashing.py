import tracemalloc

from video_thumbnail_sheets.hashing import hash_file


def test_hash_is_deterministic(tmp_path):
    path = tmp_path / "file.bin"
    path.write_bytes(b"hello world" * 1000)

    assert hash_file(path) == hash_file(path)


def test_different_content_yields_different_hash(tmp_path):
    path_a = tmp_path / "a.bin"
    path_b = tmp_path / "b.bin"
    path_a.write_bytes(b"content A" * 500)
    path_b.write_bytes(b"content B" * 500)

    assert hash_file(path_a) != hash_file(path_b)


def test_empty_file_hashes_without_error(tmp_path):
    path = tmp_path / "empty.bin"
    path.write_bytes(b"")

    assert isinstance(hash_file(path), str)
    assert len(hash_file(path)) > 0


def test_memory_use_stays_bounded_for_large_file(tmp_path):
    # Write a 64 MiB file, then confirm hashing it never allocates anywhere
    # near its full size in Python-tracked memory - proof the implementation
    # streams in fixed-size chunks rather than reading the whole file at once.
    path = tmp_path / "large.bin"
    chunk = b"\x00" * (1024 * 1024)
    with path.open("wb") as f:
        for _ in range(64):
            f.write(chunk)

    tracemalloc.start()
    try:
        hash_file(path, chunk_size=1024 * 1024)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    file_size = path.stat().st_size
    assert peak < file_size / 4  # well under the full 64 MiB file
