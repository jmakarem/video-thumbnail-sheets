## Why

Reviewing large collections of video files one-by-one (to check content, quality, or find a specific clip) is slow. A batch tool that walks a folder tree and produces one contact-sheet image per video - a grid of evenly-spaced thumbnails plus key file metadata - lets someone scan an entire library visually without opening a media player for each file.

## What Changes

- New standalone Python command-line program, `video-thumbnail-sheets`, that recursively scans a source directory for video files and generates one thumbnail-sheet JPEG per video.
- Thumbnail grid dimensions (rows x columns) and individual thumbnail pixel size are configurable via CLI arguments, with sane defaults.
- Each sheet is stamped with file details: file name, run time (duration), codec (when it can be determined), pixel dimensions (width x height), and a fast non-cryptographic content hash of the source file.
- Output mirrors the source directory's folder structure under the chosen destination directory; each output file is named `<original-stem>-thumbs.jpg` (e.g. `movie.mp4` -> `movie-thumbs.jpg`).
- Each individual thumbnail in the grid is labeled with the video timestamp (e.g. `MM:SS` or `HH:MM:SS`) at which that frame was captured, rendered in a small font distinct from the sheet's main detail header.
- The CLI prints live progress as it runs: which file is currently being processed and what stage it's in (probing, sampling, extracting, hashing, composing, writing), not just a summary at the end.
- Built on open-source tooling: FFmpeg/ffprobe for frame extraction and media probing, Pillow for image compositing and text overlay, and a fast hashing library (e.g. xxhash) for the file hash - all invoked from Python, targeting Windows as the primary runtime.
- **New Capabilities**: `video-thumbnail-sheets` - the end-to-end behavior of scanning, sampling, rendering, and writing thumbnail sheets.

## Capabilities

### New Capabilities
- `video-thumbnail-sheets`: given a source directory and destination directory, recursively discovers video files, extracts evenly-spaced thumbnail frames per video, renders them into a configurable grid with a metadata header, and writes the result to a mirrored destination path.

### Modified Capabilities
- None. This is a new, standalone project; no existing specs are changed.

## Impact

- **New project directory**: `C:\Save Zone\projects\video-thumbnail-sheets` (name confirmed in design.md) - a self-contained Python project (source, dependency manifest, README) is created there; nothing in the current repository's own source tree is touched.
- **External dependency**: requires FFmpeg (specifically `ffprobe` and `ffmpeg` executables) to be present on the system `PATH` at runtime; this is a system-level install, not a Python package, and is documented as a prerequisite.
- **New Python dependencies**: an FFmpeg wrapper (e.g. `ffmpeg-python` or direct `subprocess` calls to `ffprobe`/`ffmpeg`), `Pillow` for image composition, and a fast hash library (e.g. `xxhash`) - all open source, pip-installable.
- **Assumptions recorded for review** (reasonable defaults chosen to avoid blocking on minor detail, revisit if wrong):
  - "Print file details" means overlaying the details as a text header/footer on the generated sheet image itself, not writing a separate sidecar file.
  - Thumbnail frames are sampled at evenly-spaced timestamps across each video's duration (rows x columns total frames), skipping the extreme first/last fraction of a second where files often show black frames.
  - Videos are matched by common file extensions (e.g. `.mp4`, `.mkv`, `.avi`, `.mov`, `.webm`, `.flv`, `.wmv`) rather than deep content sniffing; configurable/extendable if needed later.
  - "Same file name with `-thumbs.jpg` extension" means appending `-thumbs.jpg` to the original filename's stem (keeping the sheet's own extension as `.jpg`), not replacing the original extension in place.
