## Context

See `proposal.md` - Why. This is a new, standalone Python CLI project (no existing codebase to integrate with), targeting Windows, to be created at `C:\Save Zone\projects\video-thumbnail-sheets`. The core technical problem is: for an arbitrary video file, cheaply extract N evenly-spaced frames and basic metadata (duration, codec, dimensions), then composite them into one labeled JPEG - repeated over a whole directory tree, without one bad file aborting the run.

## Goals / Non-Goals

**Goals:**
- Pick a frame-extraction/probing approach that works across the wide range of consumer video containers/codecs without a custom decoder.
- Pick an image-compositing approach that can lay out a grid and draw a readable text header/footer without a heavy GUI/graphics stack.
- Keep the file-hash step fast even on large video files (multi-GB), per the spec's explicit "no need to be collision-free" allowance.
- Define a project layout and packaging approach that's easy to run and easy to hand off (README, requirements, single entry point).

**Non-Goals:**
- GPU-accelerated decoding or transcoding performance tuning - this is a batch/offline tool, not a real-time pipeline.
- A GUI - command-line only, per the request.
- Cross-platform support beyond Windows - Windows is the stated target; nothing here deliberately breaks other platforms, but nothing is tested against them either.
- Video content analysis (scene detection, thumbnail "best frame" selection) - sampling is time-based, not content-aware.

## Decisions

### Decision 1: Use FFmpeg/ffprobe as the media engine, invoked from Python

**Why:** FFmpeg is the de facto open-source standard for reading metadata (`ffprobe`) and extracting frames (`ffmpeg -ss ... -frames:v 1 ...`) from virtually any container/codec combination a user is likely to have, without writing or depending on per-codec decode logic. It runs well on Windows as a standalone executable.

**Alternatives considered:**
- **OpenCV (`cv2.VideoCapture`)**: pure-Python-callable, no external executable needed, but its container/codec support on Windows depends on the OS's installed codecs/DirectShow filters and is less consistent than FFmpeg for obscure formats; seeking to precise timestamps is also less reliable than FFmpeg's own seek handling. Rejected as the primary engine, but noted as a fallback option if a shop wants to avoid the external FFmpeg dependency for a narrower set of formats.
- **MoviePy**: a friendlier Python wrapper around FFmpeg, but adds a dependency layer and pulls in extra requirements (e.g., NumPy, ImageIO) for functionality this project does not need (editing/composition of video) - it would only be used here for frame grabs, which plain `ffmpeg`/`ffprobe` subprocess calls do more directly. Rejected in favor of calling FFmpeg directly (via `ffmpeg-python` or `subprocess`) to keep the dependency surface small.

**Consequence:** FFmpeg becomes a required system-level prerequisite (not pip-installable), which must be documented and checked for at startup (see Risks).

### Decision 2: Use Pillow for grid compositing and text overlay

**Why:** Pillow is the standard open-source Python imaging library, handles JPEG output natively, and its `ImageDraw` module is sufficient for pasting a grid of thumbnail frames and drawing a text metadata block - no need for a heavier library.

**Alternatives considered:** OpenCV could also composite images and draw text, but Pillow's font/text rendering is noticeably better-looking and simpler to use for a readable metadata header than OpenCV's `cv2.putText`. Since FFmpeg (not OpenCV) is already doing the video decoding, adding OpenCV only for compositing would be an extra dependency for no real gain.

**Per-thumbnail timestamp labels:** each grid cell is stamped with the capture timestamp already computed during sampling (Decision 4), rendered at a noticeably smaller font size than the sheet's main detail header so it reads as a per-cell caption rather than competing with it. Labels are drawn at a fixed corner of each cell (e.g. bottom-left) over a thin semi-transparent background strip, so the text stays legible against bright or busy video frames without obscuring most of the thumbnail. Format is `MM:SS`, switching to `HH:MM:SS` only when the video's duration is an hour or longer, keeping the label short at small thumbnail sizes.

### Decision 3: Use xxHash for the file hash

**Why:** The spec explicitly asks for a fast algorithm and explicitly waives collision resistance. `xxhash` (via the `xxhash` PyPI package, a binding to the open-source xxHash C library) is significantly faster than MD5/SHA-family hashes at scale, which matters when hashing multi-gigabyte video files across a whole library.

**Alternatives considered:** `hashlib`'s built-in `blake2b` (fast, no extra dependency, cryptographic-grade but usable non-cryptographically) is a reasonable fallback if avoiding a third-party hashing dependency is preferred; it's slower than xxHash but still faster than MD5/SHA-1/SHA-256 in most builds. Document both; default to `xxhash` for speed, allow falling back to `blake2b` if the dependency is undesirable.

### Decision 4: Sample frames by fixed timestamp offsets computed from duration and cell count

**Why:** `rows x columns` gives a fixed cell count `N`. Timestamps are computed as `N` evenly-spaced points across `[start_margin, duration - end_margin]`, where a small margin (e.g., a few percent of duration, capped at a couple of seconds) avoids frequently-black leading/trailing frames. This is simple, deterministic, and matches the spec's "evenly spread across duration" requirement without any content analysis.

**Alternatives considered:** Scene-detection-based sampling (picking "interesting" frames) was considered and rejected as out of scope (Non-Goals) - it adds real complexity and a slower per-video pass for a feature that wasn't requested.

### Decision 5: Project layout and packaging

A single pip-installable package under `C:\Save Zone\projects\video-thumbnail-sheets`:
```
video-thumbnail-sheets/
  README.md
  requirements.txt
  pyproject.toml
  src/
    video_thumbnail_sheets/
      __init__.py
      cli.py            # argument parsing, entry point
      discovery.py       # recursive video discovery + path mirroring
      probe.py           # ffprobe wrapper (duration/codec/dimensions)
      sampling.py         # timestamp computation
      extract.py          # ffmpeg frame extraction
      hashing.py           # fast file hash
      sheet.py              # Pillow grid + text overlay compositing
      pipeline.py            # per-file orchestration + error handling
  tests/
    ...
```
A console-script entry point (`video-thumbnail-sheets` command, or `python -m video_thumbnail_sheets`) takes `--source`, `--destination`, `--rows`, `--columns`, `--thumb-width`, `--thumb-height`, and an overwrite-policy flag, per the spec's configurability requirements.

**Why a `src/` package layout with clear module boundaries:** each spec requirement (discovery/mirroring, probing, sampling, extraction, hashing, compositing) maps to one module, so the failure-isolation requirement ("processing continues past individual file failures") is straightforward to implement as a per-file try/except in `pipeline.py` around calls into otherwise-independent modules.

### Decision 6: Report progress via a simple stage-reporting callback, not a logging framework or progress-bar library

**Why:** `process_video` already moves through a fixed, known sequence of stages (probing, sampling, extracting, hashing, composing, writing). Threading an optional callback parameter through it - invoked with `(video_path, stage)` at each transition - lets `cli.py` print `"<file>: <stage>"` to stdout (flushed immediately, since Windows console output can otherwise buffer and appear to lag) without changing the pipeline's return values or error handling.

**Alternatives considered:**
- **Python's `logging` module**: would work but adds configuration (handlers, formatters, log levels) this single-purpose CLI doesn't need - the pipeline already fully isolates and reports failures via `ProcessResult`/`RunSummary` (Decision from `pipeline.py`'s design), so progress output is a separate, simpler concern: just "what's happening right now."
- **A progress-bar library (e.g. `tqdm`)**: rejected for the same reason as MoviePy in Decision 1 - an extra dependency for something a plain `print(..., flush=True)` call already covers, since the requirement is "name the file and stage," not a percentage/ETA bar. Nothing here precludes adding one later if that's wanted.

## Risks / Trade-offs

- **[Risk] FFmpeg is an external, non-pip dependency the user must install separately on Windows and have on `PATH`.** → Mitigation: `cli.py` checks for `ffmpeg`/`ffprobe` availability at startup and fails fast with a clear, actionable message (including a link/pointer to an FFmpeg Windows build) rather than failing confusingly partway through a large batch run.
- **[Risk] Some real-world files are corrupt, DRM-protected, or use codecs FFmpeg can't decode.** → Mitigation: per-file try/except in the pipeline (spec requirement "processing continues past individual file failures"); failures are collected and reported in a run summary rather than raising.
- **[Risk] Very large source trees (thousands of videos) mean a long sequential run.** → Mitigation: not solved in this design pass - noted as a natural future enhancement (e.g., a worker pool) but out of scope for the initial version; sequential processing is simplest to get correct first and matches no stated performance requirement.
- **[Risk] Windows path length limits (traditionally 260 chars) could bite when mirroring deep source trees into a destination path.** → Mitigation: document the limitation; where feasible, use Windows' extended-length path prefix (`\\?\`) internally when constructing destination paths.
- **[Trade-off] Time-based frame sampling is simple and predictable but won't skip black bars, static/title cards, or opening logos the way a "smart" sampler might.** → Accepted: matches the stated requirement (evenly spread across duration) and keeps the implementation and its behavior easy to reason about and test.
- **[Risk] Small configured thumbnail sizes leave little room for a legible per-cell timestamp label.** → Mitigation: scale the label font proportionally with thumbnail size down to a minimum readable floor, and use the shorter `MM:SS` format whenever possible to save horizontal space.

## Migration Plan

Not applicable - this is a brand-new, standalone project with no prior version or existing users to migrate. Initial setup is: create the project directory, install FFmpeg system-wide, `pip install` the project's own requirements, then run against a small test folder before pointing it at a full library.

## Open Questions

- Exact default values for rows/columns/thumbnail size are left to `tasks.md`/implementation time (e.g., 4x4 grid, 320x180 per thumbnail) - a specific number doesn't change the spec's contract that defaults exist and are documented.
- Whether the overwrite policy defaults to "skip existing" or "always overwrite" is an implementation default to document in the README; either choice satisfies the spec's requirement that behavior be consistent and reported, so it doesn't need to block planning.
