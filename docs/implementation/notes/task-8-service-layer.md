# Task 8: Service Layer — Implementation Notes

## Overview

The Video Service Layer orchestrates the complete video processing
workflow by coordinating three existing modules: Video Analyzer,
Frame Planner, and FFmpeg Executor.  It contains NO planning
algorithms, NO FFmpeg logic, and NO metadata parsing.

## Architecture

```
process_video(input_path, output_path, removal_percentage, ...)
    │
    ├─ _validate_request(...)
    │      └─ Check paths, percentage, strategy
    │
    ├─ analyze_video(input_path) → VideoMetadata
    │
    ├─ _build_config(...) → PlannerConfig
    │
    ├─ plan_removal(metadata, config) → FrameRemovalPlan
    │
    └─ execute_removal(plan, metadata, input_path, output_path) → ExecutionResult
```

## Module Responsibilities

| Module | Responsibility |
|--------|---------------|
| `errors.py` | Service-level error hierarchy |
| `models.py` | ProcessingStatus, ProgressEvent, ProcessingResult |
| `progress.py` | Callback-based progress reporting |
| `service.py` | Top-level orchestration |

## Public API

```python
from src.video_service import process_video

result = process_video(
    input_path="/video.mp4",
    output_path="/output.mp4",
    removal_percentage=10.0,
    strategy="distributed",
    seed=42,
    block_size=30,
    min_gap=1,
    on_progress=lambda event: print(event.status, event.message),
)
```

## Progress Reporting

Callback-based, UI-independent:

```python
ProgressCallback = Callable[[ProgressEvent], None]

@dataclass(frozen=True)
class ProgressEvent:
    status: ProcessingStatus
    message: str
```

Statuses (in order):
1. `INITIALIZING` — Validating request
2. `ANALYZING_VIDEO` — Extracting metadata via ffprobe
3. `PLANNING` — Generating frame removal plan
4. `EXECUTING_FFMPEG` — Running FFmpeg
5. `COMPLETED` — Processing complete

## Error Handling

| Lower-level Error | Service Error |
|-------------------|---------------|
| `AnalyzerError` | `AnalyzerServiceError` |
| `ValidationError` | `PlannerServiceError` |
| `PlanningError` | `PlannerServiceError` |
| `ExecutorError` | `ExecutorServiceError` |
| Invalid request params | `InvalidRequestError` |

All inherit from `ServiceError(Exception)`.

## Design Decisions

1. **Callback-based progress**: No UI dependency, no console printing, no CLI code.
2. **Error wrapping**: Lower-level errors wrapped in service-level errors for clean caller experience.
3. **No retries**: Errors propagate immediately. Retry logic belongs in the caller.
4. **No background workers**: Synchronous execution only.
5. **Config building**: Service converts string strategy to Strategy enum, builds PlannerConfig internally.
6. **No module modification**: Service only calls existing public APIs.

## Request Validation

Validates before calling any module:
- `input_path`: non-empty string
- `output_path`: non-empty string
- `removal_percentage`: number in (0.0, 50.0]
- `strategy`: one of "distributed", "random", "uniform"

## Test Coverage

- Successful workflow: 5 tests
- Analyzer failure: 3 tests
- Planner failure: 2 tests
- Executor failure: 3 tests
- Invalid request: 8 tests
- Progress reporting: 5 tests
- Strategy variants: 3 tests
- Config forwarding: 4 tests
- Error hierarchy: 2 tests
- Models: 3 tests
- **Total: 38 tests**

## Specification References

- ARCHITECTURE.md: Video Processing Pipeline (Service layer)
- Frame Planner Specification: Input/output contract
- ADR-002: Backend technology (Python + FastAPI)
- ADR-003: Video engine (FFmpeg)
