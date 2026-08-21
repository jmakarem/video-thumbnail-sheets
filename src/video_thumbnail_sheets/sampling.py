"""Timestamp computation for evenly-spaced thumbnail sampling."""
from typing import List


def compute_sample_timestamps(
    duration: float,
    count: int,
    margin_fraction: float = 0.05,
    max_margin: float = 2.0,
) -> List[float]:
    """Return `count` timestamps (seconds) spread evenly across duration.

    A small margin is trimmed from the start and end (a fraction of the
    duration, capped at max_margin seconds) to avoid frequently-black
    leading/trailing frames. For very short videos where the margin would
    consume the whole duration, the margin is dropped and the full
    [0, duration] range is used instead, so a full grid is always produced.
    """
    if count <= 0:
        return []
    if duration <= 0:
        return [0.0] * count

    margin = min(duration * margin_fraction, max_margin)
    start, end = margin, duration - margin
    if end <= start:
        start, end = 0.0, duration

    if count == 1:
        return [(start + end) / 2]

    step = (end - start) / (count - 1)
    return [start + i * step for i in range(count)]
