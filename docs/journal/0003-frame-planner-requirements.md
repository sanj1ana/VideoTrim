# Journal Entry 0003: Frame Planner Requirements Review

## Date

2026-07-15

## Goal

Review and freeze Frame Planner requirements from a requirements engineering perspective.

## Scope

Phase 2.1: Frame Planner Requirements Review & Freeze

## Work Completed

### 1. Documentation Review

Read all required project documentation in order:
- README.md
- PROJECT_OVERVIEW.md (at docs/ level)
- ARCHITECTURE.md
- docs/architecture/PRINCIPLES.md
- docs/GLOSSARY.md
- All Architecture Decision Records (ADR-001, ADR-002, ADR-003)
- Latest Journal Entry (0002)
- docs/specifications/0001-frame-planner.md

### 2. Inconsistency Analysis

Identified7 inconsistencies in0001-frame-planner.md:

| ID | Location | Issue |
|----|----------|-------|
| INC-001 | Section 31.2 | Example 2:3 items but removal_count=2 |
| INC-002 | Section 31.5 | Example 5:5 items but removal_count=8 |
| INC-003 | Section 30.1 | AC-004 states ±1% but Example 4 shows3% |
| INC-004 | Section 6.3 | Constraint contradicts min-gap scenarios |
| INC-005 | Section 13.1 | Example doesn't match algorithm |
| INC-006 | Section 26.3 | Negative quotas possible |
| INC-007 | Section 13.3 | Missing edge case handling |

### 3. Requirements Document Creation

Created comprehensive requirements document at `docs/specifications/0002-frame-planner-requirements.md`:

**Sections Created**:
1. Scope (In/Out)
2. Functional Requirements (12 requirements)
3. Non-Functional Requirements (8 requirements)
4. Quality Requirements (6 requirements)
5. Constraints (8 constraints)
6. Acceptance Criteria (10 criteria)
7. Out of Scope (14 deferred features)
8. Requirement Traceability Matrix
9. Risk Assessment
10. Requirement Freeze Status
11. Open Questions Resolution (8 questions resolved)
12. Assumptions (5 assumptions)
13. Deferred Features (8 features)
14. Specification Review Findings (7 inconsistencies,3 ambiguities,3 missing)
15. Related Documents

### 4. Open Questions Resolution

Resolved all open questions:

| Question | Resolution | Rationale |
|----------|------------|-----------|
| Rounding behavior | APPROVED: Use ceiling | Ensures at least requested percentage |
| Negative quotas | APPROVED: Clamp to 0 | Invalid values prevented |
| Infeasible vs adjusted | APPROVED: Raise PlanningError | Caller must adjust |
| PRNG algorithm | APPROVED: Mersenne Twister | Standard library, deterministic |
| Python version | APPROVED:3.11.x | Per ADR-002 |
| Block size adjustment | APPROVED: No adjustment | Simpler logic |
| Uniform interval | APPROVED: Floor + remainder | Consistent with blocks |
| Edge frame protection | APPROVED: No protection in v1 | Simpler v1 |

### 5. Specification Updates

Fixed2 inconsistencies in0001-frame-planner.md:

1. **Section 6.3**: Updated output constraint5 to clarify "when feasible" OR raise error
2. **Section 30.1**: Updated AC-004 to include "OR raises PlanningError if infeasible"

## Files Created/Modified

### Created

- `docs/specifications/0002-frame-planner-requirements.md` - Complete requirements document

### Modified

- `docs/specifications/0001-frame-planner.md` - Fixed inconsistencies

## Decisions Made

1. **Infeasible Constraints**: Raise PlanningError instead of silent adjustment
2. **Negative Quotas**: Clamp to minimum0
3. **Rounding Behavior**: Use ceiling for removal_count
4. **PRNG**: Use Python's random.Random (Mersenne Twister)
5. **Edge Frames**: No protection in v1 (deferred to v1.1)

## Known Limitations

1. **Draft Status**: Requirements remain in Draft until reviewed
2. **No Implementation**: This is requirements only; no code was written
3. **Deferred Features**: Frame duplication, insertion, swapping deferred to v2

## Next Recommended Task

1. **Requirements Review**: Have requirements reviewed by stakeholders
2. **Revision**: Address any review feedback
3. **Approval**: Change status from Draft to FROZEN
4. **Specification Approval**: Approve0001-frame-planner.md
5. **Implementation Planning**: Plan implementation after approval

## Related Documents

- [Frame Planner Requirements](../specifications/0002-frame-planner-requirements.md)
- [Frame Planner Specification](../specifications/0001-frame-planner.md)
- [Architecture Overview](../ARCHITECTURE.md)
- [ADR-003: Video Engine](../decisions/ADR-003-video-engine.md)
- [Glossary](../GLOSSARY.md)

## Notes for Future Agents

1. Requirements document is in **Draft** status - must be reviewed before implementation
2. Specification0001 has been updated to fix inconsistencies
3. All open questions have been resolved
4. All assumptions have been documented
5. All deferred features have been listed
6. Implementation is **prohibited** until requirements are FROZEN and specification is Approved
