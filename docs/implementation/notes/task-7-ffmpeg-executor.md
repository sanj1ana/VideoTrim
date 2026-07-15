# Task 7: FFmpeg Executor — Implementation Notes

## Overview

The FFmpeg Executor consumes a `FrameRemovalPlan` and produces a
processed video file via FFmpeg.  It never generates planning
decisions — all planning logic lives in the Frame Planner.

## Architecture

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
    │      └─ Full ffmpeg CLI args list
    │
    └─ _run_ffmpeg(cmd)
           └─ subprocess.run with timeout
```

## Module Responsibilities

| Module | Responsibility |
|--------|---------------|
| `errors.py` | Domain exceptions |
| `builder.py` | Pure functions: filter generation, command assembly |
| `executor.py` | Top-level entry — coordinates validation → build → run |

## FFmpeg Command

```bash
ffmpeg -y -nostdin \
  -i <input> \
  -filter_complex "[0:v]select='not(eq(n\,0)+eq(n\,100)+...)',setpts=N/FRAME_RATE/TB[out]" \
  -map "[out]" \
  -c:a copy \
  <output>
```

### Flag Explanation

| Flag | Purpose |
|------|---------|
| `-y` | Overwrite output without prompting |
| `-nostdin` | Prevent ffmpeg from reading stdin (batch mode) |
| `-i <input>` | Input file path |
| `-filter_complex` | Video filter graph |
| `[0:v]` | Select first input's video stream |
| `select='not(...)'` | Drop frames matching removal indices |
| `setpts=N/FRAME_RATE/TB` | Reset PTS after frame removal |
| `[out]` | Output stream label |
| `-map [out]` | Map filtered stream to output |
| `-c:a copy` | Copy audio without re-encoding |

## Filter Construction

### Select Filter

Each frame to remove generates an `eq(n\,INDEX)` term.
Multiple terms are joined with `+`:

```
select='not(eq(n\,0)+eq(n\,100)+eq(n\,200))'
```

### PTS Reset

After removing frames, timestamps must be recalculated:

```
setpts=N/FRAME_RATE/TB
```

- `N`: Frame count (0, 1, 2, ...)
- `FRAME_RATE`: Input frame rate
- `TB`: Timebase

## Error Handling

| Error | Condition |
|-------|-----------|
| `InvalidInputError` | Input file does not exist |
| `InvalidOutputPathError` | Output directory does not exist |
| `FFmpegNotFoundError` | ffmpeg binary not on PATH |
| `ProcessFailureError` | ffmpeg exits with non-zero code |
| `InterruptedExecutionError` | Timeout (3600s) or OS error or KeyboardInterrupt |
| `ExecutorError` | Invalid plan data |

All errors inherit from `ExecutorError`.

## Design Decisions

1. **Exact plan consumption**: Executor never recalculates or modifies the plan.
2. **Audio copy**: `-c:a copy` preserves original audio without re-encoding.
3. **PTS reset**: `setpts=N/FRAME_RATE/TB` is the standard approach for timestamp recalculation after frame removal.
4. **`-nostdin`**: Prevents ffmpeg from reading stdin in batch/non-interactive mode.
5. **`-y`**: Overwrites output without prompting.
6. **3600s timeout**: Generous timeout for large video processing.
7. **Path validation first**: Checked before spawning ffmpeg subprocess.
8. **filter_complex vs vf**: Using `-filter_complex` for stream label `[out]` mapping.

## Test Coverage

- Select filter tests: 6 tests
- Command builder tests: 5 tests
- Executor integration tests: 12 tests
- Error class tests: 10 tests
- ExecutionResult tests: 2 tests
- **Total: 35 tests**

## Specification References

- ARCHITECTURE.md: Video Processing Pipeline (Encoder component)
- ADR-003: Video Engine (FFmpeg selection)
- Frame Planner Specification: Output contract
