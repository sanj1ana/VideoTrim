# Implementation Plan: Frame Planner v1

---

**Status**: APPROVED
**Version**: 1.0
**Date**: 2026-07-15
**Based On**: [Frame Planner Specification (0001)](../specifications/0001-frame-planner.md), [Frame Planner Requirements (0002)](../specifications/0002-frame-planner-requirements.md)
**Required Review**: NO

---

## 1. Overview

This document provides the complete implementation execution plan for Frame Planner v1. It divides the module into small, independent, reviewable tasks that can be executed by different AI agents without requiring architectural decisions.

The Frame Planner is a backend pipeline component that generates deterministic frame removal plans. It receives video metadata from the Video Analyzer and produces a plan specifying which frames to remove. The planner is stateless, pure-function (input → output), uses no external dependencies beyond the language standard library, and performs no file I/O.

---

## 2. Implementation Strategy

### 2.1 Order Rationale

Implementation follows a **bottom-up dependency order**: data models first, then leaf components (validator, block generator, distribution engine), then the orchestrator, then the public interface, and finally tests.

This order is chosen because:

1. **Data models (Task 1)** are the foundation — every other task depends on them
2. **Validator (Task 2)** is a leaf component with no internal dependencies beyond models
3. **Block Generator (Task 3)** is a leaf component — pure computation on models
4. **Distribution Engine (Task 4)** depends on models only — contains the core algorithmic complexity
5. **Orchestrator (Task 5)** wires together Tasks 1–4 — must be implemented after its dependencies
6. **Public Interface (Task 6)** adds error types and the entry point — thin wrapper over orchestrator
7. **Tests (Tasks 7–8)** validate everything — written alongside or after implementation

### 2.2 Module Dependencies

```
Task 1: Data Models          ← no internal dependencies
Task 2: Validator            ← depends on Task 1
Task 3: Block Generator      ← depends on Task 1
Task 4: Distribution Engine  ← depends on Task 1
Task 5: Orchestrator         ← depends on Tasks 1, 2, 3, 4
Task 6: Public Interface     ← depends on Tasks 1, 5
Task 7: Unit Tests           ← depends on Tasks 1–6
Task 8: Integration Tests    ← depends on Tasks 1–6
```

### 2.3 Technology Stack

Per ADR-002:

- **Language**: Python 3.11.x
- **Data Validation**: Pydantic
- **Testing**: pytest
- **Linting**: ruff
- **Style**: PEP 8, 88-char line length, Google-style docstrings

---

## 3. Module Breakdown

### Task 1: Core Data Models

**Description**: Define all data structures used by the Frame Planner using Pydantic models.

**Scope**:
- `VideoMetadata` — input model (total_frames, frame_rate, duration_seconds, width, height, codec, format)
- `PlannerConfig` — input model (removal_percentage, seed, block_size, min_gap, strategy)
- `Block` — internal model (start_frame, end_frame, frame_count, removals_assigned)
- `FrameRemovalPlan` — output model (frames_to_remove, total_frames, removal_count, actual_percentage, seed_used, strategy_used, blocks)
- `Strategy` — enum (distributed, random, uniform)

**Files**:
- `backend/src/frame_planner/models.py`
- `backend/src/frame_planner/__init__.py`

---

### Task 2: Configuration & Input Validation

**Description**: Implement all input validation and feasibility checking per Specification Sections 5.3, 16.1, 16.2.

**Scope**:
- `validate_metadata(metadata: VideoMetadata)` — validates all metadata fields (rules V1–V3)
- `validate_config(config: PlannerConfig)` — validates all config fields (rules V4–V8)
- `validate_feasibility(total_frames, removal_count, min_gap)` — checks if removal is possible (rules F1–F2)
- `calculate_max_removals(total_frames, min_gap)` — helper for feasibility check

**Files**:
- `backend/src/frame_planner/validator.py`

---

### Task 3: Adaptive Block Generator

**Description**: Implement adaptive block creation and quota assignment per Specification Sections 14.2–14.4.

**Scope**:
- `create_adaptive_blocks(total_frames, block_size) -> list[Block]` — creates blocks with adaptive sizing
- `assign_quotas(blocks, total_removals) -> list[int]` — proportional quota assignment with rounding adjustment (clamp to ≥ 0)
- Handles single-block case (Section 14.5: when total_frames < 2 * block_size)
- Handles remainder frame distribution (Section 14.3)

**Files**:
- `backend/src/frame_planner/block_generator.py`

---

### Task 4: Distribution Engine

**Description**: Implement all three distribution strategies and min-gap enforcement per Specification Sections 13.1–13.4.

**Scope**:
- `initialize_rng(seed) -> Random` — deterministic PRNG initialization
- `is_valid_position(position, existing_positions, min_gap) -> bool` — min-gap check (Section 25.3)
- `distribute_in_block(block, quota, min_gap, rng) -> list[int]` — core block distribution with retry logic
- `distribute_strategy_distributed(blocks, quotas, min_gap, rng) -> list[int]` — distributed strategy
- `distribute_strategy_random(blocks, quotas, min_gap, rng) -> list[int]` — random strategy
- `distribute_strategy_uniform(total_frames, removal_count, min_gap) -> list[int]` — uniform strategy (Section 13.3: floor interval + remainder)
- Anti-pattern enforcement (Section 13.4): consecutive removal check, clustering check
- Retry logic: max 100/block, max 1000 total (Section 15.2)

**Files**:
- `backend/src/frame_planner/distribution.py`

---

### Task 5: Removal Planner (Orchestrator)

**Description**: Implement the main planning workflow that wires together all components per Specification Section 26.1.

**Scope**:
- `plan_removal(metadata, config) -> FrameRemovalPlan` — main orchestration function
- Workflow: validate → check feasibility → init RNG → create blocks → assign quotas → distribute → sort → build plan
- Seed handling: use provided seed or generate random seed (Section 12.1)
- Strategy dispatch: route to correct distribution function based on config.strategy
- Plan assembly: calculate actual_percentage, populate all output fields

**Files**:
- `backend/src/frame_planner/planner.py`

---

### Task 6: Public Interface & Error Types

**Description**: Define custom error types and expose the public API.

**Scope**:
- `PlanningError(Exception)` — raised for infeasible constraints (Section 20.1)
- `InternalError(Exception)` — raised for bugs (Section 20.1)
- Error message format: `[Error Type]: [Description] - [Context]` (Section 20.2)
- Public API: re-export `plan_frame_removal`, `VideoMetadata`, `PlannerConfig`, `FrameRemovalPlan`
- `__init__.py` exports

**Files**:
- `backend/src/frame_planner/errors.py`
- `backend/src/frame_planner/__init__.py` (update)

---

### Task 7: Unit Tests

**Description**: Comprehensive unit test suite covering all components and acceptance criteria.

**Scope**:
- Test validator: all validation rules (V1–V8), all feasibility rules (F1–F2)
- Test block generator: adaptive sizing, quota assignment, single-block case, remainder handling
- Test distribution engine: all 3 strategies, min-gap enforcement, anti-pattern rules, retry logic
- Test orchestrator: full workflow, seed handling, strategy dispatch
- Test determinism: same inputs → same output (property-based)
- Test edge cases: single frame, two frames, very short video, very long video, 50% removal, zero min_gap, large min_gap, exact division, uneven division
- Test errors: invalid inputs, infeasible constraints
- Test output constraints: sorted indices, no duplicates, valid range, count match

**Files**:
- `backend/tests/unit/test_frame_planner_models.py`
- `backend/tests/unit/test_frame_planner_validator.py`
- `backend/tests/unit/test_frame_planner_block_generator.py`
- `backend/tests/unit/test_frame_planner_distribution.py`
- `backend/tests/unit/test_frame_planner_planner.py`
- `backend/tests/unit/test_frame_planner_errors.py`

---

### Task 8: Integration Tests

**Description**: End-to-end tests verifying the complete planning pipeline.

**Scope**:
- Full pipeline test: metadata + config → valid FrameRemovalPlan
- Example verification: test all 5 examples from Specification Section 31
- Round-trip test: generate plan, verify all output constraints (Section 16.3)
- Performance test: verify O(N) time complexity (AC-008)
- Memory test: verify O(N) space complexity (AC-009)
- Coverage verification: ensure > 90% line coverage (AC-010)

**Files**:
- `backend/tests/integration/test_frame_planner_pipeline.py`

---

## 4. Dependency Graph

```
┌─────────────────────────────────────────────────────────────┐
│                    Task 1: Data Models                       │
└────────┬────────────┬────────────┬──────────────────────────┘
         │            │            │
         ▼            ▼            ▼
┌────────────┐ ┌────────────┐ ┌────────────────────┐
│ Task 2:    │ │ Task 3:    │ │ Task 4:            │
│ Validator  │ │ Block Gen  │ │ Distribution Engine │
└─────┬──────┘ └─────┬──────┘ └─────┬──────────────┘
      │              │              │
      └──────────────┼──────────────┘
                     ▼
            ┌────────────────┐
            │ Task 5:        │
            │ Orchestrator   │
            └───────┬────────┘
                    ▼
            ┌────────────────┐
            │ Task 6:        │
            │ Public Interface│
            └───────┬────────┘
                    │
         ┌──────────┴──────────┐
         ▼                     ▼
┌────────────────┐    ┌────────────────┐
│ Task 7:        │    │ Task 8:        │
│ Unit Tests     │    │ Integration    │
└────────────────┘    └────────────────┘
```

### Implementation Order

```
Phase 1: Task 1 (Data Models)
Phase 2: Task 2 (Validator) + Task 3 (Block Generator) + Task 4 (Distribution Engine)  [parallel]
Phase 3: Task 5 (Orchestrator)
Phase 4: Task 6 (Public Interface)
Phase 5: Task 7 (Unit Tests) + Task 8 (Integration Tests)  [parallel]
```

**Note**: Phase 2 tasks are independent and can be implemented in parallel by different agents. Phase 5 tests can also be parallelized.

---

## 5. Requirement Mapping

### Functional Requirements

| Requirement | Task(s) | Notes |
|-------------|---------|-------|
| FR-001: Input Validation | Task 2 | All validation rules V1–V8 |
| FR-002: Feasibility Check | Task 2 | calculate_max_removals + comparison |
| FR-003: Deterministic Plan | Task 4, Task 5 | Seed-based RNG + orchestration |
| FR-004: Adaptive Block | Task 3 | create_adaptive_blocks |
| FR-005: Quota Assignment | Task 3 | assign_quotas with clamp |
| FR-006: Distributed Strategy | Task 4 | distribute_strategy_distributed |
| FR-007: Random Strategy | Task 4 | distribute_strategy_random |
| FR-008: Uniform Strategy | Task 4 | distribute_strategy_uniform |
| FR-009: Min-Gap Enforcement | Task 4 | is_valid_position |
| FR-010: Plan Output | Task 1, Task 5 | Models + assembly |
| FR-011: Error Handling | Task 6 | Error types + messages |
| FR-012: Anti-Pattern | Task 4 | Anti-pattern rules in distribution |

### Non-Functional Requirements

| Requirement | Task(s) | Notes |
|-------------|---------|-------|
| NFR-001: Performance-Time | Task 4, Task 5 | O(N) algorithm design |
| NFR-002: Performance-Space | Task 4, Task 5 | O(N) memory usage |
| NFR-003: Determinism | Task 4, Task 5 | Seed-based PRNG |
| NFR-004: Testability | All | No external deps, pure functions |
| NFR-005: Maintainability | All | PEP 8, type hints, docstrings |
| NFR-006: Modularity | All | Clear component separation |
| NFR-007: Extensibility | Task 4, Task 5 | Strategy dispatch pattern |
| NFR-008: Reliability | Task 2, Task 4 | Edge case handling |

### Quality Requirements

| Requirement | Task(s) | Notes |
|-------------|---------|-------|
| QR-001: Distribution Quality | Task 4 | Anti-pattern rules |
| QR-002: No Large Clusters | Task 4 | Sliding window check |
| QR-003: No Edge Bias | Task 4 | Block-based distribution |
| QR-004: Deterministic Output | Task 4, Task 5 | Seed propagation |
| QR-005: Error Clarity | Task 6 | Error message format |
| QR-006: Code Quality | All | PEP 8, type hints, docstrings |

---

## 6. Acceptance Criteria Mapping

| Criterion | Task(s) | Verification Method |
|-----------|---------|---------------------|
| AC-001: Valid Frame Indices | Task 7 | Unit test: all indices in [0, total_frames), no duplicates |
| AC-002: Deterministic Output | Task 7 | Property test: hash comparison of outputs |
| AC-003: Min-Gap Respected | Task 7 | Unit test: check gap between all removal pairs |
| AC-004: Removal Percentage | Task 7 | Unit test: |actual - requested| ≤ 1% OR PlanningError |
| AC-005: Edge Case Handling | Task 7 | Edge case test suite: all 10 edge cases from Section 19 |
| AC-006: Invalid Input | Task 7 | Validation test suite: all invalid input patterns |
| AC-007: Infeasible Constraint | Task 7 | Feasibility test suite: all infeasible patterns |
| AC-008: Performance Time | Task 8 | Performance test: O(N) scaling |
| AC-009: Performance Space | Task 8 | Memory profiling: O(N) scaling |
| AC-010: Test Coverage | Task 7, Task 8 | Coverage report: > 90% line coverage |

---

## 7. Unit Test Mapping

### Test-to-Acceptance-Criteria Matrix

| Acceptance Criterion | Test File | Test Purpose |
|---------------------|-----------|--------------|
| AC-001 | test_frame_planner_planner.py | Verify all frame indices in valid range, no duplicates |
| AC-001 | test_frame_planner_distribution.py | Verify distribution produces valid indices |
| AC-002 | test_frame_planner_planner.py | Verify same inputs → same plan (hash comparison) |
| AC-003 | test_frame_planner_distribution.py | Verify all gaps ≥ min_gap |
| AC-003 | test_frame_planner_planner.py | Verify min-gap in full pipeline |
| AC-004 | test_frame_planner_planner.py | Verify percentage accuracy or PlanningError |
| AC-005 | test_frame_planner_planner.py | Test all 10 edge cases from Section 19 |
| AC-005 | test_frame_planner_validator.py | Test edge case validation |
| AC-006 | test_frame_planner_validator.py | Test all invalid input patterns |
| AC-006 | test_frame_planner_errors.py | Test error message clarity |
| AC-007 | test_frame_planner_validator.py | Test infeasible constraint detection |
| AC-007 | test_frame_planner_errors.py | Test PlanningError messages |
| AC-008 | test_frame_planner_pipeline.py | Performance test with large inputs |
| AC-009 | test_frame_planner_pipeline.py | Memory profiling with large inputs |
| AC-010 | (all test files) | Coverage report |

### Test Categories

| Category | Files | Count (approx) |
|----------|-------|-----------------|
| Model validation | test_frame_planner_models.py | ~10 tests |
| Input validation | test_frame_planner_validator.py | ~20 tests |
| Block generation | test_frame_planner_block_generator.py | ~15 tests |
| Distribution | test_frame_planner_distribution.py | ~25 tests |
| Planning pipeline | test_frame_planner_planner.py | ~30 tests |
| Error handling | test_frame_planner_errors.py | ~10 tests |
| Integration | test_frame_planner_pipeline.py | ~15 tests |
| **Total** | | **~125 tests** |

---

## 8. Definition of Done

### Task 1: Core Data Models

| Condition | Description |
|-----------|-------------|
| Required FRs | FR-010 (output structure) |
| Required ACs | AC-001 (valid indices model constraint) |
| Deliverables | `models.py`, `__init__.py` |
| Documentation | Docstrings on all models and fields |
| Test Coverage | Model instantiation and validation tests |
| Completion | All models importable, all fields typed, all constraints expressed |

### Task 2: Configuration & Input Validation

| Condition | Description |
|-----------|-------------|
| Required FRs | FR-001, FR-002 |
| Required ACs | AC-006, AC-007 |
| Deliverables | `validator.py` |
| Documentation | Docstrings on all functions |
| Test Coverage | All validation rules V1–V8, F1–F2 tested |
| Completion | All invalid inputs rejected with clear errors, all infeasible cases detected |

### Task 3: Adaptive Block Generator

| Condition | Description |
|-----------|-------------|
| Required FRs | FR-004, FR-005 |
| Required ACs | AC-005 (block-related edge cases) |
| Deliverables | `block_generator.py` |
| Documentation | Docstrings on all functions |
| Test Coverage | Various video lengths, single-block case, remainder handling |
| Completion | All frames assigned to exactly one block, quotas sum to removal_count |

### Task 4: Distribution Engine

| Condition | Description |
|-----------|-------------|
| Required FRs | FR-003, FR-006, FR-007, FR-008, FR-009, FR-012 |
| Required ACs | AC-001, AC-002, AC-003, AC-004 |
| Deliverables | `distribution.py` |
| Documentation | Docstrings on all functions |
| Test Coverage | All 3 strategies, min-gap, anti-patterns, retry logic |
| Completion | All strategies produce valid distributions, determinism verified |

### Task 5: Removal Planner (Orchestrator)

| Condition | Description |
|-----------|-------------|
| Required FRs | FR-003, FR-010 |
| Required ACs | AC-002, AC-004, AC-005 |
| Deliverables | `planner.py` |
| Documentation | Docstrings on all functions |
| Test Coverage | Full workflow, seed handling, strategy dispatch |
| Completion | plan_removal returns valid FrameRemovalPlan for all valid inputs |

### Task 6: Public Interface & Error Types

| Condition | Description |
|-----------|-------------|
| Required FRs | FR-011 |
| Required ACs | AC-006, AC-007 |
| Deliverables | `errors.py`, updated `__init__.py` |
| Documentation | Docstrings on error classes |
| Test Coverage | Error instantiation, message format |
| Completion | All error types importable, messages follow format specification |

### Task 7: Unit Tests

| Condition | Description |
|-----------|-------------|
| Required FRs | All FRs verified |
| Required ACs | AC-001 through AC-007, AC-010 |
| Deliverables | 6 test files |
| Documentation | Test docstrings explaining what each test verifies |
| Test Coverage | > 90% line coverage |
| Completion | All tests pass, all ACs covered |

### Task 8: Integration Tests

| Condition | Description |
|-----------|-------------|
| Required FRs | All FRs verified end-to-end |
| Required ACs | AC-008, AC-009, AC-010 |
| Deliverables | 1 integration test file |
| Documentation | Test docstrings |
| Test Coverage | Full pipeline, all 5 examples, performance, memory |
| Completion | All tests pass, performance targets met |

---

## 9. Review Gates

| After Task | Review Focus | Blocks |
|------------|--------------|--------|
| Task 1 | Model correctness, field types, constraint expressions | Tasks 2–6 |
| Task 2 | Validation completeness, error messages | Task 5 |
| Task 3 | Block algorithm correctness, quota math | Task 5 |
| Task 4 | Strategy correctness, determinism, min-gap enforcement | Task 5 |
| Task 5 | Orchestration correctness, plan assembly | Task 6 |
| Task 6 | Error types, public API surface | Tasks 7–8 |
| Task 7 | Test coverage, test quality | Task 8 |
| Task 8 | Integration correctness, performance | None |

**Rules**:
- Implementation may not proceed to the next task until the current task's review passes
- Tasks in the same phase (e.g., Tasks 2, 3, 4) may proceed in parallel but each must pass review before Task 5 begins
- Review criteria: code follows PEP 8, type hints present, docstrings complete, tests pass

---

## 10. Risk Analysis

### Implementation Risks

| ID | Risk | Likelihood | Impact | Mitigation |
|----|------|------------|--------|------------|
| R-001 | PRNG non-determinism across Python versions | Medium | High | Pin Python 3.11.x per ADR-002; document in A-002 |
| R-002 | Floating-point rounding in percentage calculation | Medium | Medium | Use integer arithmetic where possible; ceiling for removal_count |
| R-003 | Off-by-one errors in frame indexing | Medium | High | Comprehensive index validation in Task 2; boundary tests in Task 7 |
| R-004 | Negative quotas from rounding adjustment | Medium | High | Clamp to ≥ 0 in Task 3 (already specified in Section 26.3) |
| R-005 | Retry exhaustion in tight constraint scenarios | Low | High | Max retries specified (100/block, 1000 total); clear error messages |
| R-006 | Single-block edge case for short videos | Medium | Medium | Dedicated test cases for videos shorter than 2 * block_size |
| R-007 | Uniform strategy interval handling | Medium | Medium | Floor + remainder approach per OQ-007; edge case tests |

### Mitigation Strategy

All risks are addressed by the specification's existing mitigations. The implementation plan's task structure ensures each risk is handled by the appropriate component and verified by tests.

---

## 11. Estimated Complexity

| Task | Complexity | Justification |
|------|------------|---------------|
| Task 1: Data Models | Low | Pydantic models, straightforward field definitions |
| Task 2: Validator | Low | Rule-based validation, mostly comparisons |
| Task 3: Block Generator | Medium | Adaptive sizing algorithm, quota math with rounding |
| Task 4: Distribution Engine | High | Three strategies, min-gap enforcement, retry logic, anti-pattern rules |
| Task 5: Orchestrator | Medium | Wiring components, strategy dispatch, plan assembly |
| Task 6: Public Interface | Low | Error classes and re-exports |
| Task 7: Unit Tests | Medium | ~125 tests across 6 files, property-based tests |
| Task 8: Integration Tests | Low | End-to-end tests, performance verification |

---

## 12. Recommended Implementation Order

```
EXECUTION SEQUENCE

Phase 1 — Foundation
  └─ Task 1: Core Data Models
     Deliverables: models.py, __init__.py
     Review Gate: Model correctness

Phase 2 — Components (parallel)
  ├─ Task 2: Configuration & Input Validation
  │  Deliverables: validator.py
  │  Review Gate: Validation completeness
  │
  ├─ Task 3: Adaptive Block Generator
  │  Deliverables: block_generator.py
  │  Review Gate: Algorithm correctness
  │
  └─ Task 4: Distribution Engine
     Deliverables: distribution.py
     Review Gate: Strategy correctness, determinism

Phase 3 — Integration
  └─ Task 5: Removal Planner (Orchestrator)
     Deliverables: planner.py
     Review Gate: Orchestration correctness

Phase 4 — Interface
  └─ Task 6: Public Interface & Error Types
     Deliverables: errors.py, updated __init__.py
     Review Gate: API surface, error messages

Phase 5 — Verification (parallel)
  ├─ Task 7: Unit Tests
  │  Deliverables: 6 test files
  │  Review Gate: Coverage > 90%, all ACs covered
  │
  └─ Task 8: Integration Tests
     Deliverables: 1 test file
     Review Gate: All tests pass, performance targets met
```

---

## 13. Future Work

The following items are explicitly **out of scope** for this implementation plan and belong to future phases:

| Item | Future Version | Reference |
|------|----------------|-----------|
| Frame Duplication | v2 | Section 28.1, DF-001 |
| Frame Insertion | v2 | Section 28.1, DF-002 |
| Frame Swapping | v2 | Section 28.1, DF-003 |
| Content-Aware Distribution | v2 | Section 28.2, DF-004 |
| Scene-Boundary-Aware Blocks | v2 | Section 28.3, DF-005 |
| Edge Exclusion Parameter | v1.1 | Section 28.4, DF-006 |
| Priority Frames | v2 | Section 28.4, DF-007 |
| Weight Map | v2 | Section 28.4, DF-008 |
| API Endpoint (FastAPI) | Phase 4 | Separate task for REST API exposure |
| Video Analyzer Integration | Phase 3 | Depends on Video Analyzer implementation |
| Video Encoder Integration | Phase 5 | Depends on Video Encoder implementation |

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-07-15 | Lead Software Architect | Initial implementation plan |

---

## Related Documents

- [Frame Planner Specification](../specifications/0001-frame-planner.md)
- [Frame Planner Requirements](../specifications/0002-frame-planner-requirements.md)
- [Architecture Overview](../ARCHITECTURE.md)
- [ADR-002: Backend Technology](../decisions/ADR-002-backend.md)
- [ADR-003: Video Engine](../decisions/ADR-003-video-engine.md)
- [AI Agent Guide](../AI_AGENT_GUIDE.md)
- [Glossary](../GLOSSARY.md)
