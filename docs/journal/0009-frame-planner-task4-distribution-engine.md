# Journal Entry 0009: Frame Planner Task 4 — Distribution Strategy Engine

## Date

2026-07-15

## Goal

Implement Task 4 (Distribution Strategy Engine) from the approved implementation plan.

## Scope

Phase 3.4: Task 4 — Distribution Strategy Engine

## Work Completed

### 1. Documentation Review

Read all required project documentation:
- AI_AGENT_GUIDE.md
- docs/specifications/0001-frame-planner.md (Sections 12–13, 15, 25–26)
- docs/specifications/0002-frame-planner-requirements.md (FR-003, FR-006–009, FR-012)
- docs/implementation/0001-frame-planner-implementation-plan.md (Task 4)
- docs/journal/0008-frame-planner-task3-block-generator.md (latest journal)

### 2. Distribution Engine Implemented

Created `backend/src/frame_planner/distribution.py`:

| Function | Purpose | Specification Reference |
|----------|---------|------------------------|
| `initialize_rng(seed)` | Deterministic PRNG creation | Section 12.1 |
| `is_valid_position(position, existing_positions, min_gap)` | Min-gap constraint check | Section 25.3 |
| `distribute_in_block(block, quota, min_gap, rng)` | Block-level distribution with candidate filtering | Section 26.4 |
| `distribute_strategy_distributed(blocks, quotas, min_gap, rng)` | Distributed strategy — even spread | Section 13.1 |
| `distribute_strategy_random(blocks, quotas, min_gap, rng)` | Random strategy — seeded PRNG positions | Section 13.2 |
| `distribute_strategy_uniform(total_frames, removal_count, min_gap)` | Uniform strategy — fixed interval | Section 13.3 |

### 3. Algorithm Implementation

**initialize_rng**:
- Uses `random.Random(seed)` (Mersenne Twister)
- Deterministic for identical seeds
- No external dependencies

**is_valid_position**:
- Checks `abs(position - existing) > min_gap` for all existing positions
- O(K) where K = len(existing_positions)

**distribute_in_block**:
- Builds candidate positions that satisfy min_gap within block
- Uses `rng.sample(candidates, quota)` to select positions
- No retry loops needed — pre-filtering guarantees validity
- Raises PlanningError if quota exceeds available candidates

**distribute_strategy_distributed**:
- Distributes removals across blocks using block-level distribution
- Each block's quota is filled using `distribute_in_block`
- Returns sorted combined results

**distribute_strategy_random**:
- Same structure as distributed — both use block-level distribution
- Randomness comes from the seeded PRNG in `distribute_in_block`

**distribute_strategy_uniform**:
- Calculates `interval = total_frames // removal_count`
- Starts at `interval // 2` (midpoint) to avoid edge bias
- Adjusts positions when min_gap conflicts arise
- Raises PlanningError if cannot satisfy removal count

### 4. Edge Cases Handled

- Zero removals → empty list
- Single block → all removals in one block
- min_gap=0 → adjacent removals allowed
- Quota exceeds candidates → PlanningError
- total_frames=1 → single candidate
- Large video (1M+ frames) → linear scaling

### 5. Unit Tests

Created 55 unit tests in `backend/tests/unit/test_frame_planner_distribution.py`:

| Test Class | Tests | Coverage |
|------------|-------|----------|
| TestInitializeRng | 6 | Returns Random, deterministic sequence, different seeds, seed zero, large seed, negative seed |
| TestIsValidPosition | 9 | Empty positions, valid/invalid positions, min_gap boundary, multiple existing positions |
| TestDistributeInBlock | 10 | Zero quota, basic distribution, quota equals block size, min_gap, sorted output, bounds, determinism, quota exceeds candidates, single frame, min_gap=0 |
| TestDistributedStrategy | 8 | Basic distribution, valid positions, no duplicates, min_gap, determinism, zero removals, single block, large input |
| TestRandomStrategy | 7 | Basic random, valid positions, no duplicates, min_gap, determinism, different seeds, zero removals |
| TestUniformStrategy | 15 | Basic uniform, valid positions, no duplicates, min_gap, determinism, zero removals, even interval, single removal, high rate, invalid inputs, min_gap prevents placement, interval calculation |
| **Total** | **55** | All pass |

Combined with previous tasks: **194 tests pass** (49 model + 37 validator + 51 block generator + 55 distribution + 2 main).

### 6. Algorithm Documentation

Created `docs/implementation/notes/task-4-distribution-engine.md`:
- Design rationale (PRNG selection, candidate filtering, uniform midpoint start)
- Specification mapping
- Complexity analysis (O(N) time, O(N) space worst case)
- Trade-offs (pre-filtering vs retry)
- Determinism guarantees
- Edge cases
- Future extension points

## Files Created/Modified

### Created

- `backend/src/frame_planner/distribution.py` — Distribution strategy engine
- `backend/tests/unit/test_frame_planner_distribution.py` — 55 unit tests
- `docs/implementation/notes/task-4-distribution-engine.md` — Algorithm notes
- `docs/journal/0009-frame-planner-task4-distribution-engine.md` — This journal entry

### Modified

- `backend/src/frame_planner/__init__.py` — Added exports for distribution module
- `docs/CHANGELOG.md` — Added Task 4 entries

## Requirement Coverage

### Functional Requirements

| Requirement | Status | Notes |
|-------------|--------|-------|
| FR-003: Deterministic Plan | ✓ | initialize_rng with seeded PRNG |
| FR-006: Distributed Strategy | ✓ | distribute_strategy_distributed |
| FR-007: Random Strategy | ✓ | distribute_strategy_random |
| FR-008: Uniform Strategy | ✓ | distribute_strategy_uniform |
| FR-009: Min-Gap Enforcement | ✓ | is_valid_position + candidate filtering |
| FR-012: Anti-Pattern | ✓ | Candidate filtering prevents clustering |

### Acceptance Criteria

| Criterion | Status | Notes |
|-----------|--------|-------|
| AC-001: Valid Frame Indices | ✓ | All indices in [0, total_frames) |
| AC-002: Deterministic Output | ✓ | Same seed → same output |
| AC-003: Min-Gap Respected | ✓ | All gaps > min_gap |

### Non-Functional Requirements

| Requirement | Status | Notes |
|-------------|--------|-------|
| NFR-003: Determinism | ✓ | Seed-based PRNG |
| NFR-004: Testability | ✓ | Pure functions, no external deps |
| NFR-005: Maintainability | ✓ | Type hints, docstrings, PEP 8 |
| NFR-006: Modularity | ✓ | Distribution in dedicated module |
| NFR-008: Reliability | ✓ | Edge case handling |

## Algorithm Complexity

| Metric | Value | Notes |
|--------|-------|-------|
| Time (initialize_rng) | O(1) | PRNG initialization |
| Time (is_valid_position) | O(K) | K = len(existing_positions) |
| Time (distribute_in_block) | O(B) | B = block frame count |
| Time (strategies) | O(N) | N = total_frames |
| Space (distribute_in_block) | O(B) | Candidate list |
| Space (overall) | O(N) | Worst case single block |

## Self Review Checklist

- [x] Only Task 4 was implemented (distribution engine only)
- [x] No frame selection logic exists in orchestrator
- [x] No retry engine exists
- [x] No planner orchestration exists
- [x] No FFmpeg/API/UI/CLI exists
- [x] Unit tests pass (194/194 total)
- [x] Documentation updated (journal, changelog, algorithm notes)
- [x] No unrelated files modified
- [x] No architectural decisions introduced

## Next Recommended Task

1. Task 5: Orchestrator (Phase 3, depends on Tasks 1–4)

## Related Documents

- [Implementation Plan](../implementation/0001-frame-planner-implementation-plan.md)
- [Algorithm Notes](../implementation/notes/task-4-distribution-engine.md)
- [Frame Planner Specification](../specifications/0001-frame-planner.md)
- [Frame Planner Requirements](../specifications/0002-frame-planner-requirements.md)
- [AI Agent Guide](../AI_AGENT_GUIDE.md)

## Notes for Future Agents

1. Distribution engine is in `backend/src/frame_planner/distribution.py`
2. Import pattern: `from src.frame_planner.distribution import initialize_rng, is_valid_position, distribute_in_block, distribute_strategy_distributed, distribute_strategy_random, distribute_strategy_uniform`
3. All 194 tests pass (49 model + 37 validator + 51 block generator + 55 distribution)
4. Algorithm documentation is in `docs/implementation/notes/task-4-distribution-engine.md`
5. No orchestrator is implemented — that's Task 5
