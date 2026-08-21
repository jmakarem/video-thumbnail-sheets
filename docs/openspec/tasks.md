## 1. Project scaffolding

- [x] 1.1 Create the project directory at `C:\Save Zone\projects\video-thumbnail-sheets` with the `src/video_thumbnail_sheets/` package layout from design.md, and verify `python -m video_thumbnail_sheets --help` runs (even as a stub) without import errors
- [x] 1.2 Add `pyproject.toml`/`requirements.txt` listing dependencies (an FFmpeg wrapper or plain `subprocess` usage, `Pillow`, `xxhash`) and verify `pip install -e .` (or `pip install -r requirements.txt`) succeeds in a clean virtual environment
- [x] 1.3 Add a startup check for `ffmpeg`/`ffprobe` on `PATH` and verify it prints a clear, actionable error (with install guidance) when FFmpeg is missing, instead of failing deep in the pipeline

## 2. Video discovery and destination mirroring

- [x] 2.1 Implement recursive source-directory scanning filtered to known video extensions and verify with a unit test using a nested temp directory containing a mix of video and non-video files
- [x] 2.2 Implement destination-path mirroring (relative path from source root re-created under destination root, creating intermediate directories as needed) and verify with a unit test asserting the correct destination path for a deeply nested source file
- [x] 2.3 Implement the `<stem>-thumbs.jpg` output naming rule (last extension only stripped) and verify with unit tests covering single-dot and multi-dot filenames

## 3. Media probing

- [x] 3.1 Implement an `ffprobe`-based probe returning duration, codec name, and pixel dimensions for a given video path, and verify against a small set of sample video files with known properties
- [x] 3.2 Handle probe failures (corrupt/unreadable file, unknown codec) by returning a partial/unknown result rather than raising, and verify with a test using a deliberately invalid/truncated file

## 4. Frame sampling and extraction

- [x] 4.1 Implement timestamp computation for N evenly-spaced sample points across a video's duration, with a small start/end margin, and verify with unit tests for various duration/cell-count combinations, including short videos
- [x] 4.2 Implement single-frame extraction at a given timestamp via FFmpeg and verify it returns a decodable image for a real sample video
- [x] 4.3 Handle extraction failures for an individual timestamp/file gracefully (e.g., substitute a blank/placeholder cell) and verify the sheet still completes when one frame in the grid fails

## 5. Fast file hashing

- [x] 5.1 Implement streaming file hashing (constant memory regardless of file size) using the chosen fast algorithm, and verify output is deterministic and correct memory usage stays bounded on a large test file

## 6. Sheet composition

- [x] 6.1 Implement grid compositing of the sampled thumbnails at the configured rows/columns/thumbnail size using Pillow, and verify the output image dimensions match the configured grid exactly
- [x] 6.2 Implement the text detail overlay (file name, duration, codec, dimensions, hash) and verify all fields render and remain legible at the default thumbnail size
- [x] 6.3 Verify graceful rendering when a field is unavailable (e.g., codec unknown) by checking the overlay shows a placeholder instead of crashing or leaving a blank gap
- [x] 6.4 Implement per-thumbnail timestamp label rendering (small font, `MM:SS`/`HH:MM:SS`, positioned per cell) using the timestamp computed during sampling (task 4.1), and verify each rendered cell's label matches its sampled timestamp in a test sheet

## 7. Per-file pipeline and run summary

- [x] 7.1 Implement per-video orchestration (discover -> probe -> sample -> extract -> hash -> compose -> write) wrapped in per-file error handling and verify one corrupted file among several valid ones does not stop the run
- [x] 7.2 Implement the existing-output-file policy (documented overwrite/skip behavior) and verify a second run against the same source/destination pair follows the documented behavior consistently
- [x] 7.3 Implement a final run summary (counts of written/skipped/failed files, with failure reasons) printed at the end of a run, and verify it accurately reflects a run containing a mix of successes and failures

## 8. CLI and configuration

- [x] 8.1 Implement CLI argument parsing for `--source`, `--destination`, `--rows`, `--columns`, `--thumb-width`, `--thumb-height`, and an overwrite-policy flag, with documented defaults, and verify `--help` output lists all options with their defaults
- [x] 8.2 Validate CLI inputs (source directory exists, rows/columns/dimensions are positive integers) and verify invalid input produces a clear error before any processing begins

## 9. Documentation and end-to-end verification

- [x] 9.1 Write the project README covering installation (including the FFmpeg system prerequisite), usage examples, CLI options and defaults, and output naming/mirroring behavior
- [x] 9.2 Run the tool end-to-end against a sample directory tree with several real video files and verify the output tree mirrors the source structure with correctly named, correctly composed sheets

## 10. Progress feedback

- [x] 10.1 Add a stage-reporting callback threaded through `process_video` (probing/sampling/extracting/hashing/composing/writing) that prints the current file name and stage to stdout as the pipeline runs, and verify via a captured-stdout test that each file/stage transition is printed in order for a multi-video run
