# video-thumbnail-sheets

Recursively scan a directory of videos and generate a thumbnail-sheet JPEG
for each one: a configurable grid of frames sampled evenly across the
video's duration, each labeled with its own capture timestamp, plus a
header showing the file name, duration, codec, dimensions, and a fast
content hash of the source file.

The planning documents behind this project (proposal, spec, design,
tasks) live under [`docs/openspec/`](docs/openspec/) and are the source of
truth for its intended behavior.

## Prerequisites

- **Python 3.10+**
- **FFmpeg** (`ffmpeg` and `ffprobe`) installed and available on `PATH`.
  This is a system-level dependency, not a Python package.
  - Windows: `winget install Gyan.FFmpeg`
  - Or download a build from https://www.gyan.dev/ffmpeg/builds/ and add
    its `bin/` directory to `PATH`.

  The tool checks for both executables at startup and prints an actionable
  error (rather than failing partway through a run) if either is missing.

## Installation

```powershell
python -m venv .venv
.\.venv\Scripts\pip install -e .
```

This installs the `video-thumbnail-sheets` console script (and the
`python -m video_thumbnail_sheets` module entry point) along with its
Python dependencies: `Pillow` (image compositing) and `xxhash` (fast file
hashing).

The console script only lands on `PATH` inside an **activated** venv. Each
new PowerShell window needs:

```powershell
.\.venv\Scripts\Activate.ps1
```

(the prompt changes to `(.venv) PS ...` once it's active). Without
activating, either run the script by its full path
(`.\.venv\Scripts\video-thumbnail-sheets.exe ...`) or use
`.\.venv\Scripts\python.exe -m video_thumbnail_sheets ...` instead.

## Usage

```powershell
video-thumbnail-sheets --source "D:\Videos" --destination "D:\Thumbnails"
```

With custom grid settings:

```powershell
video-thumbnail-sheets `
  --source "D:\Videos" `
  --destination "D:\Thumbnails" `
  --rows 3 --columns 4 `
  --thumb-width 320 --thumb-height 180 `
  --overwrite
```

### Options

| Option            | Default | Description                                                              |
|-------------------|---------|----------------------------------------------------------------------------|
| `--source`         | *(required)* | Directory to scan recursively for videos.                          |
| `--destination`     | *(required)* | Output directory; the source directory structure is mirrored here. |
| `--rows`             | `4`    | Number of thumbnail rows per sheet.                                      |
| `--columns`           | `4`    | Number of thumbnail columns per sheet.                                 |
| `--thumb-width`         | `320`  | Width in pixels of each individual thumbnail.                        |
| `--thumb-height`         | `180`  | Height in pixels of each individual thumbnail.                       |
| `--overwrite`             | off    | Regenerate a sheet even if the destination file already exists. By default, existing sheets are skipped (not re-processed). |

## Behavior

- **Recursive discovery**: every video file (`.mp4`, `.mkv`, `.avi`, `.mov`,
  `.webm`, `.flv`, `.wmv`, `.m4v`, `.mpg`, `.mpeg`, `.ts`) under `--source`
  is discovered at any depth. Non-video files are skipped.
- **Mirrored output structure**: a video at
  `<source>/Shows/Season 1/episode.mp4` produces a sheet at
  `<destination>/Shows/Season 1/episode-thumbs.jpg`.
- **Output naming**: the sheet's filename is the source file's stem (last
  extension only) plus `-thumbs.jpg` - e.g. `clip.final.v2.mkv` becomes
  `clip.final.v2-thumbs.jpg`.
- **Per-thumbnail timestamp labels**: each cell shows the timestamp (in the
  source video) at which its frame was captured, in a small font in its
  bottom-left corner (`MM:SS`, or `HH:MM:SS` for videos an hour or longer).
- **Graceful degradation**: a video whose codec can't be determined still
  gets a sheet (with "unknown" in that field); a video ffprobe can't read
  at all is reported as a failure, and the run continues with the rest.
- **Run summary**: after processing, counts of written/skipped/failed
  files are printed, with a one-line reason for each failure.

## Development

```powershell
.\.venv\Scripts\pip install -e ".[dev]"
.\.venv\Scripts\python -m pytest
```

Most tests generate small synthetic videos on the fly via FFmpeg's `lavfi`
test source, so they require `ffmpeg`/`ffprobe` on `PATH` (they are
skipped automatically if not found).
