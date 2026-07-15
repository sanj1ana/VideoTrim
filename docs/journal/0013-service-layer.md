# Journal Entry 0013: Video Service Layer

## Date

2026-07-15

## Goal

Implement Video Service Layer (Phase 5.2) that orchestrates the complete video processing workflow.

## Scope

Phase 5.2: Service Layer

## Work Completed

### 1. Module Structure Created

`backend/src/video_service/`:

| File | Purpose |
|------|---------|
| `__init__.py` | Public API: `process_video`, models, errors |
| `service.py` | Orchestration: validate → analyze → plan → execute |
| `models.py` | Data models: ProcessingStatus, ProgressEvent, ProcessingResult |
| `errors.py` | Domain exceptions: ServiceError hierarchy |
| `progress.py` | Progress callback infrastructure |

### 2. Architecture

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

### 3. Public API

```python
process_video(
    input_path: str,
    output_path: str,
    removal_percentage: float,
    strategy: str = "distributed",
    seed: Optional[int] = None,
    block_size: int = 30,
    min_gap: int = 1,
    on_progress: Optional[ProgressCallback] = None,
) -> ProcessingResult
```

### 4. Progress Reporting

Callback-based, UI-independent:

```python
ProgressCallback = Callable[[ProgressEvent], None]

ProgressEvent(status=ProcessingStatus, message=str)
```

Statuses:
- INITIALIZING → ANALYZING_VIDEO → PLANNING → EXECUTING_FFMPEG → COMPLETED

### 5. Error Handling

| Lower-level Error | Service Error |
|-------------------|---------------|
| `AnalyzerError` | `AnalyzerServiceError` |
| `ValidationError` | `PlannerServiceError` |
| `PlanningError` | `PlannerServiceError` |
| `ExecutorError` | `ExecutorServiceError` |

All inherit from `ServiceError(Exception)`.

### 6. Tests Created

| Test Class | Tests | Coverage |
|------------|-------|----------|
| `TestSuccessfulWorkflow` | 5 | Result type, analyzer call, planner call, executor call, result data |
| `TestAnalyzerFailure` | 3 | AnalyzerError, FileNotFoundError, FFprobeError wrapping |
| `TestPlannerFailure` | 2 | ValidationError, PlanningError wrapping |
| `TestExecutorFailure` | 3 | ExecutorError, FFmpegNotFoundError, ProcessFailureError wrapping |
| `TestInvalidRequest` | 8 | Empty paths, zero/negative/over-50 percentage, invalid strategy, wrong types |
| `TestProgressReporting` | 5 | Callback called, order, no-callback, messages, failure no COMPLETED |
| `TestStrategyVariants` | 3 | distributed, random, uniform |
| `TestConfigForwarding` | 4 | seed, block_size, min_gap, defaults |
| `TestErrorHierarchy` | 2 | ServiceError base, Exception inheritance |
| `TestModels` | 3 | ProcessingStatus values, ProgressEvent fields, ProcessingResult fields |
| **Total** | **38** | All pass |

### 7. Key Design Decisions

1. **Callback-based progress**: No UI dependency, no console printing. Callers provide optional callback.
2. **Error wrapping**: Lower-level errors wrapped in service-level errors for clean caller experience.
3. **No modification of existing modules**: Service only calls existing public APIs.
4. **No retries**: Explicitly forbidden. Errors propagate immediately.
5. **No background workers**: Synchronous execution only.
6. **Config building**: Service converts string strategy to Strategy enum, builds PlannerConfig.

## Files Created/Modified

### Created

- `backend/src/video_service/__init__.py` — Public API
- `backend/src/video_service/service.py` — Orchestration
- `backend/src/video_service/models.py` — Data models
- `backend/src/video_service/errors.py` — Domain exceptions
- `backend/src/video_service/progress.py` — Progress callback
- `backend/tests/unit/test_video_service.py` — 38 unit tests
- `docs/implementation/notes/task-8-service-layer.md` — Implementation notes
- `docs/journal/0013-service-layer.md` — This journal entry

### Modified

- `docs/CHANGELOG.md` — Added Video Service entries

## Test Results

```
404 passed, 1 warning in 2.41s
```

(244 Frame Planner + 87 Video Analyzer + 35 Video Executor + 38 Video Service)

## Self Review Checklist

- [x] Service only orchestrates (no planning/FFmpeg logic)
- [x] Planner unchanged
- [x] Analyzer unchanged
- [x] Executor unchanged
- [x] No duplicated logic
- [x] Progress reporting independent from UI
- [x] No console printing
- [x] No retries
- [x] Tests pass (38/38 service, 404/404 total)

## Related Documents

- [Implementation Notes](../implementation/notes/task-8-service-layer.md)
- [Frame Planner Specification](../specifications/0001-frame-planner.md)
- [Architecture Overview](../ARCHITECTURE.md)

## Notes for Future Agents

1. Video Service is in `backend/src/video_service/`
2. Import pattern: `from src.video_service import process_video`
3. All 404 tests pass (244 Frame Planner + 87 Video Analyzer + 35 Video Executor + 38 Video Service)
4. Progress reporting uses callback pattern — no UI dependency
5. All lower-level errors are wrapped in service-level errors
6. Service builds PlannerConfig from raw parameters — callers don't need to know about PlannerConfig
