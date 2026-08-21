"""Fast, non-cryptographic streaming file hashing."""
from pathlib import Path

import xxhash

DEFAULT_CHUNK_SIZE = 1024 * 1024  # 1 MiB


def hash_file(path: Path, chunk_size: int = DEFAULT_CHUNK_SIZE) -> str:
    """Return a fast (non-cryptographic) hex digest of a file's contents.

    Reads the file in fixed-size chunks so memory use stays constant
    regardless of file size - suitable for multi-gigabyte video files.
    """
    hasher = xxhash.xxh64()
    with path.open("rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            hasher.update(chunk)
    return hasher.hexdigest()
