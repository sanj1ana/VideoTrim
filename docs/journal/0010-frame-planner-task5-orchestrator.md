# Journal Entry 0010: Frame Planner Task 5 — Orchestrator

## Date

2026-07-15

## Goal

Implement Task 5 (Frame Planner Orchestrator) from the approved implementation plan.

## Scope

Phase 3.5: Task 5 — Orchestrator

## Work Completed

### 1. Documentation Review

Read all required project documentation:
- AI_AGENT_GUIDE.md
- docs/specifications/0001-frame-planner.md (Sections 9, 12, 16, 25–26)
- docs/specifications/0002-frame-planner-requirements.md (FR-003, FR-010, AC-002, AC-004, AC-005)
- docs/implementation/0001-frame-planner-implementation-plan.md (Task 5)
- docs/journal/0009-frame-planner-task4-distribution-engine.md (latest journal)
- All existing modules: models.py, validator.py, block_generator.py, distribution.py, errors.py

### 2. Orchestrator Implemented

Created `backend/src/frame_planner/planner.py`:

| Function | Purpose |
|----------|---------|
| `plan_removal(metadata, config)` | Main orchestration — validates, blocks, distributes, assembles plan |
| `_calculate_removal_count(total_frames, pct)` | Ceiling-based removal count (per OQ-001) |
| `_generate_seed()` | Cryptographic seed generation via `secrets.randbelow` |
| `_dispatch_strategy(...)` | Routes to correct distribution function |

### 3. Cross-Block Min-Gap Fix

**Problem discovered**: The distribution engine enforced min-gap only within individual blocks. Adjacent blocks could produce removals at the boundary with gap=1 even when min_gap=1 (gap should be ≥2).

**Fix**: Modified `distribute_in_block` to accept optional `previously_selected` parameter. Updated `distribute_strategy_distributed` and `distribute_strategy_random` to pass accumulated removals across blocks.

**Optimisation**: Added `_is_valid_with_recent` helper with bisect-based sliding window — only scans the tail of `previously_selected` within `min_gap` of the current block. Keeps per-frame cost O(log R) instead of O(R).

### 4. Integration Tests

Created 50 integration tests in `backend/tests/integration/test_frame_planner_pipeline.py`:

| Test Class | Tests | Coverage |
|------------|-------|----------|
| TestCompletePlanningFlow | 4 | Happy path, percentage accuracy, block coverage, quota sums |
| TestDistributedStrategy | 3 | Basic, large gap, high removal |
| TestRandomStrategy | 3 | Basic, different seeds, zero gap |
| TestUniformStrategy | 4 | Basic, high rate, single removal, interval pattern |
| TestInvalidInputs | 6 | Zero frames, negative %, % > 50, min_gap ≥ block_size, negative seed |
| TestInfeasibleRequests | 3 | Exceeds max, video too short, tight constraints |
| TestDeterministicOutput | 6 | Same seed per strategy, no seed, seed matches config |
| TestEdgeCases | 12 | Single frame, two frames, short video, long video, 50%, zero gap, large gap, exact/uneven division, single block |
| TestOutputFields | 5 | All fields present, total_frames, strategy, percentage, quotas |
| TestPerformance | 4 | 50k frames per strategy, small block size |
| **Total** | **50** | All pass |

Combined total: **244 tests pass** in 2.37s (49 model + 37 validator + 51 block generator + 55 distribution + 50 integration + 2 main).

### 5. Algorithm Documentation

Created `docs/implementation/notes/task-5-orchestrator.md`:
- Execution flow
- Module interaction diagram
- Error propagation table
- Determinism guarantees
- Cross-block min-gap fix details with complexity analysis
- Edge cases
- Specification references

## Files Created/Modified

### Created

- `backend/src/frame_planner/planner.py` — Orchestrator module
- `backend/tests/integration/test_frame_planner_pipeline.py` — 50 integration tests
- `docs/implementation/notes/task-5-orchestrator.md` — Algorithm notes
- `docs/journal/0010-frame-planner-task5-orchestrator.md` — This journal entry

### Modified

- `backend/src/frame_planner/__init__.py` — Added `plan_removal` export
- `backend/src/frame_planner/distribution.py` — Added `previously_selected` parameter and `_is_valid_with_recent` helper for cross-block min-gap enforcement
- `docs/CHANGELOG.md` — Added Task 5 entries

## Requirement Coverage

### Functional Requirements

| Requirement | Status | Notes |
|-------------|--------|-------|
| FR-003: Deterministic Plan | ✓ | Seed-based RNG, same inputs → same plan |
| FR-010: Plan Output | ✓ | All output fields populated correctly |

### Acceptance Criteria

| Criterion | Status | Notes |
|-----------|--------|-------|
| AC-002: Deterministic Output | ✓ | Same seed → identical plan (tested per strategy) |
| AC-004: Removal Percentage | ✓ | Actual percentage close to requested, or PlanningError |
| AC-005: Edge Case Handling | ✓ | All 10 edge cases tested |

### Non-Functional Requirements

| Requirement | Status | Notes |
|-------------|--------|-------|
| NFR-003: Determinism | ✓ | Seed-based, verified in tests |
| NFR-004: Testability | ✓ | 50 integration tests, no mocks |
| NFR-005: Maintainability | ✓ | Type hints, docstrings, PEP 8 |
| NFR-006: Modularity | ✓ | Orchestrator only coordinates, no business logic |

## Self Review Checklist

- [x] Only Task 5 implemented (orchestrator only)
- [x] No new algorithms introduced in orchestrator
- [x] Existing modules reused (validator, block_generator, distribution)
- [x] No duplicated logic
- [x] Integration tests pass (244/244 total)
- [x] Documentation updated (journal, changelog, algorithm notes)
- [x] No unrelated files modified
- [x] No architectural decisions introduced

## Known Limitations

- Uniform strategy does not use blocks for distribution (works on total_frames directly). Block debug info in output reflects quotas but not actual positions.

## Next Recommended Task

1. Task 6: Public Interface & Error Types (Phase 4, depends on Tasks 1, 5)

## Related Documents

- [Implementation Plan](../implementation/0001-frame-planner-implementation-plan.md)
- [Algorithm Notes](../implementation/notes/task-5-orchestrator.md)
- [Frame Planner Specification](../specifications/0001-frame-planner.md)
- [Frame Planner Requirements](../specifications/0002-frame-planner-requirements.md)
- [AI Agent Guide](../AI_AGENT_GUIDE.md)

## Notes for Future Agents

1. Orchestrator is in `backend/src/frame_planner/planner.py`
2. Import pattern: `from src.frame_planner.planner import plan_removal`
3. All 244 tests pass (49 model + 37 validator + 51 block generator + 55 distribution + 50 integration)
4. Algorithm documentation is in `docs/implementation/notes/task-5-orchestrator.md`
5. Cross-block min-gap fix was applied to distribution.py — `distribute_in_block` now accepts `previously_selected` parameter
