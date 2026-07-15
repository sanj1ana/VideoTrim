# Journal Entry 0011: Video Analyzer

## Date

2026-07-15

## Goal

Implement Video Analyzer (Phase 4.1) responsible for extracting video metadata from media files.

## Scope

Phase 4.1: Video Analyzer

## Work Completed

### 1. Module Structure Created

`backend/src/video_analyzer/`:

| File | Purpose |
|------|---------|
| `__init__.py` | Public API: `analyze_video`, all exceptions |
| `errors.py` | Domain exceptions: `AnalyzerError`, `FileNotFoundError`, `UnsupportedMediaTypeError`, `CorruptedMediaError`, `FFprobeError`, `InvalidMetadataError` |
| `ffprobe.py` | Low-level ffprobe subprocess wrapper |
| `parser.py` | Parses ffprobe JSON output into metadata fields |
| `analyzer.py` | Top-level entry point — coordinates ffprobe → parser → model |

### 2. Supported Metadata

| Field | Source |
|-------|--------|
| total_frames | Calculated: `ceil(duration × frame_rate)` |
| frame_rate | `r_frame_rate` / `avg_frame_rate` / format tags |
| duration_seconds | Stream / format duration / format tags |
| width | Stream `width` |
| height | Stream `height` |
| codec | Stream `codec_name` |
| pixel_format | Stream `pix_fmt` |
| container_format | Format `format_name` |

### 3. Error Handling

| Error | Condition |
|-------|-----------|
| `FileNotFoundError` | File does not exist |
| `FFprobeError` | ffprobe binary missing, timeout, OS error |
| `CorruptedMediaError` | Invalid media data or invalid JSON |
| `UnsupportedMediaTypeError` | No video stream or missing fields |
| `InvalidMetadataError` | Missing codec, width, frame_rate, duration |

### 4. Tests Created

| Test File | Tests | Coverage |
|-----------|-------|----------|
| `test_video_analyzer_parser.py` | 56 | Parser functions, frame rate, duration, helpers |
| `test_video_analyzer_ffprobe.py` | 13 | ffprobe mocking, error conditions |
| `test_video_analyzer_analyzer.py` | 7 | Full pipeline, error propagation |
| `test_video_analyzer_errors.py` | 19 | Error formatting, attributes, hierarchy |
| **Total** | **87** | All pass |

### 5. Key Design Decisions

1. **ffprobe only**: Never calls ffmpeg. Only metadata extraction.
2. **No video modification**: Read-only access to media files.
3. **Existing model**: Produces `VideoMetadata` from `frame_planner.models`.
4. **Platform independent**: Uses `subprocess` — works on Windows, Linux, macOS.
5. **Defensive parsing**: Multiple fallback chains for frame rate and duration.
6. **Fraction parsing**: Handles NTSC `30000/1001` style frame rates.

## Files Created/Modified

### Created

- `backend/src/video_analyzer/__init__.py` — Public API
- `backend/src/video_analyzer/errors.py` — Domain exceptions
- `backend/src/video_analyzer/ffprobe.py` — ffprobe subprocess wrapper
- `backend/src/video_analyzer/parser.py` — Metadata parser
- `backend/src/video_analyzer/analyzer.py` — Top-level entry point
- `backend/tests/unit/test_video_analyzer_parser.py` — 56 parser tests
- `backend/tests/unit/test_video_analyzer_ffprobe.py` — 13 ffprobe tests
- `backend/tests/unit/test_video_analyzer_analyzer.py` — 7 analyzer tests
- `backend/tests/unit/test_video_analyzer_errors.py` — 19 error tests
- `docs/implementation/notes/task-6-video-analyzer.md` — Implementation notes
- `docs/journal/0011-video-analyzer.md` — This journal entry

### Modified

- `docs/CHANGELOG.md` — Added Video Analyzer entries

## Test Results

```
331 passed, 1 warning in 2.37s
```

(244 Frame Planner + 87 Video Analyzer)

## Self Review Checklist

- [x] Analyzer only extracts metadata
- [x] No video modification
- [x] No FFmpeg execution (only ffprobe)
- [x] No Frame Planner execution
- [x] Tests pass (87/87 analyzer, 331/331 total)
- [x] Documentation updated

## Related Documents

- [Implementation Notes](../implementation/notes/task-6-video-analyzer.md)
- [Frame Planner Specification](../specifications/0001-frame-planner.md)
- [Architecture Overview](../ARCHITECTURE.md)

## Notes for Future Agents

1. Video Analyzer is in `backend/src/video_analyzer/`
2. Import pattern: `from src.video_analyzer import analyze_video`
3. All 331 tests pass (244 Frame Planner + 87 Video Analyzer)
4. The analyzer produces `VideoMetadata` from `frame_planner.models`
5. Requires ffprobe on PATH (part of FFmpeg installation)
