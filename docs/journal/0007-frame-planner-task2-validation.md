# Journal Entry 0007: Frame Planner Task 2 — Configuration & Input Validation

## Date

2026-07-15

## Goal

Implement Task 2 (Configuration & Input Validation) from the approved implementation plan.

## Scope

Phase 3.2: Task 2 — Configuration & Input Validation

## Work Completed

### 1. Documentation Review

Read all required project documentation:
- AI_AGENT_GUIDE.md
- Latest Journal Entry (0006)
- docs/specifications/0001-frame-planner.md (Sections 5.3, 16, 20)
- docs/specifications/0002-frame-planner-requirements.md
- docs/implementation/0001-frame-planner-implementation-plan.md

### 2. Error Types Implemented

Created `backend/src/frame_planner/errors.py`:

| Exception | Prefix | Purpose |
|-----------|--------|---------|
| `ValidationError` | `ValueError:` | Invalid input fields or cross-field constraint violations |
| `PlanningError` | `PlanningError:` | Infeasible removal requests |

Error format follows Specification Section 20.2: `[Error Type]: [Description] - [Context]`

### 3. Validation Functions Implemented

Created `backend/src/frame_planner/validator.py`:

| Function | Purpose | Specification Rules |
|----------|---------|---------------------|
| `calculate_max_removals(total_frames, min_gap)` | Compute theoretical maximum removals | Helper for F1 |
| `validate_metadata(metadata)` | Cross-field metadata checks | V1 (guard against bypass) |
| `validate_config(config)` | Cross-field config checks | V8 (min_gap < block_size) |
| `validate_feasibility(total_frames, removal_count, min_gap)` | Check if removal is physically possible | F1, F2 |

### 4. Validation Rules Covered

**Input Validation (Section 16.1)**:
- V1–V3: Enforced by Pydantic field constraints (Task 1), guarded in validator
- V4–V7: Enforced by Pydantic field constraints (Task 1)
- V8: Cross-field — `min_gap < block_size` (new in validator)

**Feasibility Validation (Section 16.2)**:
- F1: `removal_count <= max_possible_removals` (new in validator)
- F2: `total_frames >= min_gap + 1` (new in validator)

### 5. Unit Tests

Created 37 unit tests in `backend/tests/unit/test_frame_planner_validator.py`:

| Test Class | Tests | Coverage |
|------------|-------|----------|
| TestCalculateMaxRemovals | 8 | Zero gap, various gaps, boundary values |
| TestValidateMetadata | 4 | Valid, zero frames, negative frames, error context |
| TestValidateConfig | 6 | Valid, equal gap/block, greater gap, zero gap, error context |
| TestValidateFeasibility | 14 | Feasible, exact max, over max, zero gap, video too short, error messages |
| TestErrorFormat | 4 | Prefix format, message content for both error types |
| **Total** | **37** | All pass |

Combined with Task 1: **86 tests pass** (49 model + 37 validator).

## Files Created/Modified

### Created

- `backend/src/frame_planner/errors.py` — Domain-specific exceptions
- `backend/src/frame_planner/validator.py` — Validation engine
- `backend/tests/unit/test_frame_planner_validator.py` — 37 unit tests
- `docs/journal/0007-frame-planner-task2-validation.md` — This journal entry

### Modified

- `backend/src/frame_planner/__init__.py` — Added exports for errors and validator
- `docs/CHANGELOG.md` — Added Task 2 entries

## Requirement Coverage

### Functional Requirements

| Requirement | Status | Notes |
|-------------|--------|-------|
| FR-001: Input Validation | ✓ | validate_metadata, validate_config |
| FR-002: Feasibility Check | ✓ | validate_feasibility, calculate_max_removals |

### Acceptance Criteria

| Criterion | Status | Notes |
|-----------|--------|-------|
| AC-006: Invalid Input | ✓ | All invalid inputs detected with clear error messages |
| AC-007: Infeasible Constraint | ✓ | All infeasible cases detected with suggested fix |

### Non-Functional Requirements

| Requirement | Status | Notes |
|-------------|--------|-------|
| NFR-004: Testability | ✓ | Pure functions, no external deps |
| NFR-005: Maintainability | ✓ | Type hints, docstrings, PEP 8 |
| NFR-006: Modularity | ✓ | Validator in dedicated module |
| NFR-008: Reliability | ✓ | Edge case handling (single frame, large gap) |
| QR-005: Error Clarity | ✓ | Error format: [Type]: [Description] - [Context] |
| QR-006: Code Quality | ✓ | Clean, readable, well-documented |

## Self Review Checklist

- [x] Only Task 2 was implemented (errors + validator)
- [x] No planning algorithm exists
- [x] No randomization exists
- [x] No distribution logic exists
- [x] Unit tests pass (86/86 total)
- [x] Documentation updated (journal, changelog)
- [x] No unrelated files modified
- [x] No architectural decisions introduced

## Next Recommended Task

1. Task 3: Adaptive Block Generator (Phase 2, parallel with Task 4)
2. Task 4: Distribution Engine (Phase 2, parallel with Task 3)

## Related Documents

- [Implementation Plan](../implementation/0001-frame-planner-implementation-plan.md)
- [Frame Planner Specification](../specifications/0001-frame-planner.md)
- [Frame Planner Requirements](../specifications/0002-frame-planner-requirements.md)
- [AI Agent Guide](../AI_AGENT_GUIDE.md)

## Notes for Future Agents

1. Validator is in `backend/src/frame_planner/validator.py`
2. Errors are in `backend/src/frame_planner/errors.py`
3. Import pattern: `from src.frame_planner.validator import validate_config, validate_feasibility, validate_metadata`
4. Pydantic handles field-level validation; validator handles cross-field and feasibility
5. All 86 tests pass (49 model + 37 validator)
