# Journal Entry 0012: FFmpeg Executor

## Date

2026-07-15

## Goal

Implement FFmpeg Executor (Phase 5.1) responsible for executing frame removal plans via FFmpeg.

## Scope

Phase 5.1: FFmpeg Executor

## Work Completed

### 1. Module Structure Created

`backend/src/video_executor/`:

| File | Purpose |
|------|---------|
| `__init__.py` | Public API: `execute_removal`, `ExecutionResult`, all exceptions |
| `errors.py` | Domain exceptions: `ExecutorError`, `FFmpegError`, `FFmpegNotFoundError`, `ProcessFailureError`, `InvalidInputError`, `InvalidOutputPathError`, `InterruptedExecutionError` |
| `builder.py` | FFmpeg command builder: `build_select_filter`, `build_ffmpeg_command` |
| `executor.py` | Top-level entry point: `execute_removal` |

### 2. Architecture

```
execute_removal(plan, metadata, input_path, output_path)
    │
    ├─ _validate_paths(input_path, output_path)
    │      └─ os.path.isfile / os.path.isdir checks
    │
    ├─ _validate_plan(plan)
    │      └─ Consistency checks (total_frames, removal_count, etc.)
    │
    ├─ build_select_filter(plan.frames_to_remove)
    │      └─ select='not(eq(n\,0)+eq(n\,100)+...)'
    │
    ├─ build_ffmpeg_command(input_path, output_path, filter)
    │      └─ ffmpeg -y -nostdin -i <in> -filter_complex [0:v]<filter>,setpts=N/FRAME_RATE/TB[out] -map [out] -c:a copy <out>
    │
    └─ _run_ffmpeg(cmd)
           └─ subprocess.run with timeout
```

### 3. Error Handling

| Error | Condition |
|-------|-----------|
| `InvalidInputError` | Input file does not exist |
| `InvalidOutputPathError` | Output directory does not exist |
| `FFmpegNotFoundError` | ffmpeg binary not on PATH |
| `ProcessFailureError` | ffmpeg exits with non-zero code |
| `InterruptedExecutionError` | Timeout or OS error or KeyboardInterrupt |
| `ExecutorError` | Invalid plan data |

All errors inherit from `ExecutorError`.

### 4. Tests Created

| Test Class | Tests | Coverage |
|------------|-------|----------|
| `TestBuildSelectFilter` | 6 | Filter generation for single, multiple, consecutive, empty, zero, large indices |
| `TestBuildFfmepgCommand` | 5 | Command structure, filter_complex format, paths, audio copy |
| `TestExecuteRemoval` | 12 | Success, subprocess args, missing input, missing output dir, ffmpeg not found, process failure, timeout, keyboard interrupt, OS error, frames exceed total |
| `TestExecutorErrors` | 10 | Prefix, hierarchy, attributes, messages |
| `TestExecutionResult` | 2 | Fields, immutability |
| **Total** | **35** | All pass |

### 5. Key Design Decisions

1. **Exact plan consumption**: Executor never recalculates or modifies the plan.
2. **Audio copy**: `-c:a copy` preserves original audio without re-encoding.
3. **PTS reset**: `setpts=N/FRAME_RATE/TB` recalculates timestamps after frame removal.
4. **`-nostdin`**: Prevents ffmpeg from reading stdin in batch mode.
5. **`-y`**: Overwrites output file without prompting.
6. **3600s timeout**: Generous timeout for large video processing.
7. **Path validation first**: Checked before spawning ffmpeg subprocess.

### 6. FFmpeg Command

```bash
ffmpeg -y -nostdin \
  -i <input> \
  -filter_complex "[0:v]select='not(eq(n\,0)+eq(n\,100)+...)',setpts=N/FRAME_RATE/TB[out]" \
  -map "[out]" \
  -c:a copy \
  <output>
```

### 7. FFmpeg Filter Constants (from Context7 docs)

- `n`: Frame number (0-indexed) — used in select filter
- `N`: Frame count — used in setpts expression
- `FRAME_RATE`: Input frame rate — used in setpts
- `TB`: Timebase — used in setpts
- `setpts=N/FRAME_RATE/TB`: Standard PTS reset after frame removal

## Files Created/Modified

### Created

- `backend/src/video_executor/__init__.py` — Public API
- `backend/src/video_executor/errors.py` — Domain exceptions
- `backend/src/video_executor/builder.py` — FFmpeg command builder
- `backend/src/video_executor/executor.py` — Top-level entry point
- `backend/tests/unit/test_video_executor.py` — 35 unit tests
- `docs/implementation/notes/task-7-ffmpeg-executor.md` — Implementation notes
- `docs/journal/0012-ffmpeg-executor.md` — This journal entry

### Modified

- `docs/CHANGELOG.md` — Added Video Executor entries

## Test Results

```
366 passed, 1 warning in 2.44s
```

(244 Frame Planner + 87 Video Analyzer + 35 Video Executor)

## Self Review Checklist

- [x] Executor only executes plans (never generates them)
- [x] Planner remains untouched
- [x] No planning logic in executor
- [x] Audio preserved (copy codec)
- [x] Platform independent (subprocess)
- [x] Tests pass (35/35 executor, 366/366 total)
- [x] Documentation updated

## Related Documents

- [Implementation Notes](../implementation/notes/task-7-ffmpeg-executor.md)
- [Frame Planner Specification](../specifications/0001-frame-planner.md)
- [Architecture Overview](../ARCHITECTURE.md)

## Notes for Future Agents

1. Video Executor is in `backend/src/video_executor/`
2. Import pattern: `from src.video_executor import execute_removal`
3. All 366 tests pass (244 Frame Planner + 87 Video Analyzer + 35 Video Executor)
4. The executor consumes `FrameRemovalPlan` from `frame_planner.models`
5. Requires ffmpeg on PATH
6. Audio is copied without re-encoding (`-c:a copy`)
