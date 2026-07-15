# Journal Entry 0006: Frame Planner Task 1 — Core Data Models

## Date

2026-07-15

## Goal

Implement Task 1 (Core Data Models) from the approved implementation plan.

## Scope

Phase 3.1: Task 1 — Core Data Models

## Work Completed

### 1. Documentation Review

Read all required project documentation in order:
- README.md
- AI_AGENT_GUIDE.md
- docs/ARCHITECTURE.md
- All ADRs (ADR-001, ADR-002, ADR-003)
- Latest Journal Entry (0005)
- docs/specifications/0001-frame-planner.md
- docs/specifications/0002-frame-planner-requirements.md
- docs/implementation/0001-frame-planner-implementation-plan.md

### 2. Models Implemented

Created 5 data structures in `backend/src/frame_planner/models.py`:

| Model | Type | Purpose |
|-------|------|---------|
| `Strategy` | Enum | Distribution strategy (distributed, random, uniform) |
| `VideoMetadata` | Pydantic BaseModel | Input video metadata from Video Analyzer |
| `PlannerConfig` | Pydantic BaseModel | Frame Planner configuration parameters |
| `Block` | Pydantic BaseModel | Internal block representation |
| `FrameRemovalPlan` | Pydantic BaseModel | Output frame removal plan |

### 3. Validation Constraints Applied

**VideoMetadata** (per Specification Section 5.3, rules V1–V3):
- `total_frames`: int, gt=0
- `frame_rate`: float, gt=0
- `duration_seconds`: float, gt=0
- `width`: int, gt=0
- `height`: int, gt=0
- `codec`: str, min_length=1
- `format`: str, min_length=1

**PlannerConfig** (per Specification Section 5.3, rules V4–V8):
- `removal_percentage`: float, gt=0.0, le=50.0
- `seed`: Optional[int], ge=0
- `block_size`: int, ge=1 (default=30)
- `min_gap`: int, ge=0 (default=1)
- `strategy`: Strategy (default=DISTRIBUTED)

**Block** (per Specification Section 6.2):
- `start_frame`: int, ge=0
- `end_frame`: int, gt=0
- `frame_count`: int, ge=0
- `removals_assigned`: int, ge=0

**FrameRemovalPlan** (per Specification Section 6.1):
- `frames_to_remove`: list[int]
- `total_frames`: int, gt=0
- `removal_count`: int, ge=0
- `actual_percentage`: float, ge=0.0, le=100.0
- `seed_used`: int, ge=0
- `strategy_used`: str
- `blocks`: list[Block] (default_factory=list)

### 4. Unit Tests

Created 49 unit tests in `backend/tests/unit/test_frame_planner_models.py`:

| Test Class | Tests | Coverage |
|------------|-------|----------|
| TestVideoMetadata | 11 | Valid creation, all field rejections |
| TestPlannerConfig | 14 | Defaults, explicit values, all field rejections |
| TestStrategy | 5 | Enum values, strategy count, string conversion |
| TestBlock | 6 | Valid creation, negative field rejection |
| TestFrameRemovalPlan | 9 | Valid creation, blocks, field rejections |
| TestSerialization | 4 | Roundtrip for all models, enum serialization |
| **Total** | **49** | All pass |

## Files Created/Modified

### Created

- `backend/src/frame_planner/__init__.py` — Module exports
- `backend/src/frame_planner/models.py` — Core data models
- `backend/tests/unit/test_frame_planner_models.py` — 49 unit tests
- `docs/journal/0006-frame-planner-task1-models.md` — This journal entry

### Modified

- `docs/CHANGELOG.md` — Added Task 1 entries

## Decisions Made

1. **Pydantic for validation**: Used Pydantic BaseModel with Field constraints for model-level validation (type safety, range checks). Cross-field validation (e.g., min_gap < block_size) deferred to Task 2 (Validator).
2. **Strategy as str Enum**: Used `str, Enum` base for JSON serialization compatibility.
3. **Block.frame_count as field**: Kept as an explicit field rather than computed property, matching the specification's output structure.
4. **FrameRemovalPlan.blocks defaults to empty list**: Allows plan creation without block info when not needed.

## Requirement Coverage

### Functional Requirements

| Requirement | Status | Notes |
|-------------|--------|-------|
| FR-010: Plan Output | ✓ | All output fields defined in FrameRemovalPlan |

### Acceptance Criteria

| Criterion | Status | Notes |
|-----------|--------|-------|
| AC-001: Valid Frame Indices | ✓ | Model constraints enforce valid ranges |

### Non-Functional Requirements

| Requirement | Status | Notes |
|-------------|--------|-------|
| NFR-004: Testability | ✓ | Pure data models, no external deps |
| NFR-005: Maintainability | ✓ | Type hints, docstrings, PEP 8 |
| NFR-006: Modularity | ✓ | Models in dedicated module |
| QR-006: Code Quality | ✓ | Clean, readable, well-documented |

## Self Review Checklist

- [x] Only Task 1 was implemented (models only)
- [x] No later-task functionality exists (no validation, no algorithms)
- [x] Unit tests pass (49/49)
- [x] Documentation updated (journal, changelog)
- [x] No unrelated files modified
- [x] No architectural decisions introduced

## Next Recommended Task

1. Task 2: Configuration & Input Validation (Phase 2)
2. Task 3: Adaptive Block Generator (Phase 2, parallel with Task 2)
3. Task 4: Distribution Engine (Phase 2, parallel with Tasks 2–3)

## Related Documents

- [Implementation Plan](../implementation/0001-frame-planner-implementation-plan.md)
- [Frame Planner Specification](../specifications/0001-frame-planner.md)
- [Frame Planner Requirements](../specifications/0002-frame-planner-requirements.md)
- [ADR-002: Backend Technology](../decisions/ADR-002-backend.md)
- [AI Agent Guide](../AI_AGENT_GUIDE.md)

## Notes for Future Agents

1. Models are in `backend/src/frame_planner/models.py`
2. Module exports in `backend/src/frame_planner/__init__.py`
3. Import pattern: `from src.frame_planner.models import ...`
4. Cross-field validation (min_gap < block_size) belongs in Task 2
5. All 49 tests pass
