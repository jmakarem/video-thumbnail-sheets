## Purpose

Lets someone point the tool at a folder of video files and get back one contact-sheet image per video - a configurable grid of sampled frames plus key file details - without opening each video individually.

## ADDED Requirements

### Requirement: Source and destination directories are configurable
The system SHALL accept a source directory and a destination directory as run-time inputs (e.g., command-line arguments), and SHALL NOT hard-code either path.

#### Scenario: User supplies both directories
- **WHEN** the user runs the tool with a source directory containing videos and a destination directory
- **THEN** the tool reads video files from the source directory and writes generated sheets under the destination directory

#### Scenario: Source directory does not exist
- **WHEN** the user supplies a source directory path that does not exist or is not a directory
- **THEN** the tool reports a clear error and exits without creating any output

### Requirement: Video discovery is recursive
The system SHALL recursively discover video files in the source directory, including all nested subdirectories at any depth.

#### Scenario: Nested video files
- **WHEN** the source directory contains videos both directly inside it and several subdirectory levels deep
- **THEN** every video file at every depth is discovered and processed

#### Scenario: Non-video files are ignored
- **WHEN** the source tree contains non-video files (documents, images, subtitle files, etc.)
- **THEN** those files are skipped and do not produce output or errors

### Requirement: Output mirrors the source directory structure
For each processed video, the system SHALL write its thumbnail sheet to the destination directory at the same relative path (subdirectory structure) as the source video, creating destination subdirectories as needed.

#### Scenario: Video nested two levels deep
- **WHEN** a video exists at `<source>/Shows/Season 1/episode.mp4`
- **THEN** its sheet is written to `<destination>/Shows/Season 1/episode-thumbs.jpg`, with intermediate directories created automatically if they do not already exist

### Requirement: Output file naming
The system SHALL name each generated sheet by appending `-thumbs.jpg` to the source video's filename stem (the name without its original extension), and the sheet SHALL be a JPEG image regardless of the source video's container format.

#### Scenario: Standard video file
- **WHEN** the source file is named `movie.mp4`
- **THEN** the generated sheet is named `movie-thumbs.jpg`

#### Scenario: Source filename contains multiple dots
- **WHEN** the source file is named `clip.final.v2.mkv`
- **THEN** the generated sheet is named `clip.final.v2-thumbs.jpg` (only the last extension is removed before appending the suffix)

### Requirement: Thumbnail grid dimensions are configurable
The system SHALL allow the number of rows, number of columns, and the pixel size of each individual thumbnail to be configured at run time, and SHALL use documented default values when not explicitly specified.

#### Scenario: Custom grid requested
- **WHEN** the user specifies 3 rows, 4 columns, and a thumbnail size of 320x180 pixels
- **THEN** the generated sheet contains a 3x4 grid of thumbnails, each rendered at 320x180 pixels

#### Scenario: No grid options supplied
- **WHEN** the user runs the tool without specifying rows, columns, or thumbnail size
- **THEN** the tool uses its documented default grid configuration and completes successfully

### Requirement: Thumbnail frames are sampled across the full video duration
For each video, the system SHALL extract one frame per grid cell, sampled at timestamps spread evenly across the video's duration, so the sheet represents the video from near-start to near-end.

#### Scenario: Video longer than grid cell count
- **WHEN** a 60-minute video is processed into a 2x3 (6-cell) grid
- **THEN** 6 frames are extracted at approximately evenly-spaced timestamps across the 60 minutes, not all from the same short segment

#### Scenario: Video shorter than the sampling interval implies
- **WHEN** a video is too short to yield the requested number of distinct sample points at typical frame-rate spacing
- **THEN** the system still produces the full requested grid, sampling as evenly as the video's duration allows rather than failing

### Requirement: Sheet includes file detail overlay
The system SHALL render the following details as visible text on each generated sheet: source file name, run time (duration), video codec (when determinable), pixel dimensions (width x height), and a content hash of the source file.

#### Scenario: All metadata available
- **WHEN** a video's duration, codec, and dimensions can all be read successfully
- **THEN** the sheet's text overlay shows the file name, duration, codec, dimensions, and file hash together

#### Scenario: Codec cannot be determined
- **WHEN** the codec cannot be determined for a given video (e.g., an unusual or unrecognized encoding)
- **THEN** the sheet is still generated with the other available details, and the codec field is shown as unknown rather than causing the run to fail

### Requirement: Per-thumbnail timestamp label
The system SHALL render, in a small font, the source-video timestamp at which each grid cell's frame was captured, positioned on or immediately adjacent to that cell, distinct from the sheet's main file-detail overlay.

#### Scenario: Standard grid
- **WHEN** a sheet is generated with a grid of N cells
- **THEN** each of the N thumbnails displays its own correctly computed capture timestamp, legible at the configured thumbnail size

#### Scenario: Timestamps very close together
- **WHEN** a short video's sampled timestamps fall close together (e.g. within a few seconds of each other)
- **THEN** each cell still shows its own accurately computed timestamp rather than a shared or rounded-together value

### Requirement: File hash uses a fast non-cryptographic algorithm
The system SHALL compute a content hash of each source video file using an algorithm chosen for speed over collision-resistance (a cryptographic hash is explicitly not required), and SHALL include the resulting hash value in the sheet's detail overlay.

#### Scenario: Hash computed for a large file
- **WHEN** a multi-gigabyte video file is processed
- **THEN** the system computes and displays a hash value without requiring a cryptographically secure algorithm

### Requirement: Processing continues past individual file failures
When a specific video cannot be read, probed, or decoded, the system SHALL record/report the failure for that file and SHALL continue processing the remaining discovered videos rather than aborting the entire run.

#### Scenario: One corrupt file among many
- **WHEN** the source tree contains 50 valid videos and 1 corrupted/unreadable video file
- **THEN** the tool produces sheets for the 50 valid videos, reports the 1 failure clearly, and exits indicating partial success

### Requirement: Live per-file progress feedback
While processing, the system SHALL print to the console which file is currently being processed and the current processing stage, so a user watching the run can tell it's making progress rather than appearing stalled.

#### Scenario: Processing multiple videos
- **WHEN** a run proceeds through several discovered videos in turn
- **THEN** the console output identifies the current file's name before or while it is being worked on, for each file in turn

#### Scenario: Long-running stage on one file
- **WHEN** a single file is in a slower stage (e.g. extracting sampled frames)
- **THEN** the printed output names that stage, not just the file, so the run does not appear frozen

### Requirement: Existing output is not silently lost
The system SHALL define and follow a consistent, documented behavior when a destination sheet file already exists (e.g., overwrite, skip, or a configurable choice), and SHALL NOT leave a run in a state where it is unclear which files were (re)written.

#### Scenario: Re-running on an already-processed source tree
- **WHEN** the tool is run a second time against a source tree it has already fully processed, with no configuration change
- **THEN** the documented existing-file behavior is applied consistently to every file, and the run's summary reports how many files were written, skipped, or overwritten
