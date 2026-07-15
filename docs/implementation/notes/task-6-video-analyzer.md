# Task 6: Video Analyzer — Implementation Notes

## Overview

The Video Analyzer extracts video metadata from media files using
ffprobe.  It produces a `VideoMetadata` domain object that the
Frame Planner consumes.

## Architecture

```
analyze_video(file_path)
    │
    ├─ run_ffprobe(file_path)          # ffprobe.py
    │      └─ subprocess → ffprobe -v quiet -print_format json
    │         -show_format -show_streams <file>
    │      └─ Returns raw dict (streams + format)
    │
    ├─ parse_video_metadata(raw_data)   # parser.py
    │      └─ Finds video stream
    │      └─ Extracts: frame_rate, duration, width, height,
    │         codec, pixel_format, container_format
    │      └─ Calculates: total_frames = ceil(duration × fps)
    │
    └─ VideoMetadata(...)              # from frame_planner.models
           └─ Pydantic model validation
```

## Module Responsibilities

| Module | Responsibility |
|--------|---------------|
| `errors.py` | Domain exceptions |
| `ffprobe.py` | Subprocess wrapper — calls ffprobe, returns raw dict |
| `parser.py` | Parses raw ffprobe dict into metadata fields |
| `analyzer.py` | Top-level entry — coordinates ffprobe → parser → model |

## Supported Metadata

| Field | Source | Notes |
|-------|--------|-------|
| total_frames | Calculated | `ceil(duration × frame_rate)` |
| frame_rate | `r_frame_rate` / `avg_frame_rate` | Fraction parsing (e.g., `30000/1001`) |
| duration_seconds | Stream / format `duration` | Fallback chain |
| width | Stream `width` | Pixels |
| height | Stream `height` | Pixels |
| codec | Stream `codec_name` | e.g., `h264`, `hevc` |
| pixel_format | Stream `pix_fmt` | e.g., `yuv420p` |
| container_format | Format `format_name` | e.g., `mov,mp4,m4a,3gp,3g2,mj2` |

## Frame Rate Parsing

ffprobe reports frame rate as a fraction string (e.g., `30000/1001`
for NTSC).  The parser:

1. Tries `r_frame_rate` (most reliable for CFR)
2. Falls back to `avg_frame_rate`
3. Falls back to format tags (`frame_rate`, `fps`)

## Duration Parsing

Duration may appear in multiple places:

1. Stream-level `duration` field
2. Format-level `duration` field
3. Format tags `DURATION` in `HH:MM:SS.mmm` format

## Error Handling

| Error | Condition |
|-------|-----------|
| `FileNotFoundError` | File does not exist (pre-check) |
| `FFprobeError` | ffprobe binary missing, timeout, OS error |
| `CorruptedMediaError` | Invalid data in media, invalid JSON |
| `UnsupportedMediaTypeError` | No video stream, missing fields |
| `InvalidMetadataError` | Missing codec, width, frame_rate, duration |

All errors inherit from `AnalyzerError`.

## Design Decisions

1. **ffprobe only**: Never calls ffmpeg.  Only metadata extraction.
2. **No video modification**: Read-only access to media files.
3. **Existing model**: Produces `VideoMetadata` from `frame_planner.models`.
4. **Platform independent**: Uses `subprocess` — works on Windows, Linux, macOS.
5. **Defensive parsing**: Multiple fallback chains for frame rate and duration.

## Test Coverage

- Parser unit tests: 56 tests
- FFprobe mock tests: 13 tests
- Analyzer integration tests: 7 tests
- Error class tests: 19 tests
- **Total: 87 tests**

## Specification References

- ARCHITECTURE.md: Video Processing Pipeline (Analyzer component)
- ADR-003: Video Engine (FFmpeg selection)
- Frame Planner Specification: Section 5.1 (VideoMetadata input)
