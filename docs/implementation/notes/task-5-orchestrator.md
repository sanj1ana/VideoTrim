# Task 5: Frame Planner Orchestrator — Algorithm Notes

## 1. Design Rationale

The Orchestrator coordinates previously implemented components to
produce a deterministic ``FrameRemovalPlan``.  It contains **no**
planning algorithms of its own — all business logic lives in the
validator, block generator, and distribution modules.

### Key Design Decisions

1. **Pure coordination**: The orchestrator's only job is to wire
   together existing modules in the correct order.  No new
   algorithms are introduced.

2. **Global min-gap enforcement**: The distribution engine
   originally enforced min-gap only within individual blocks.
   The orchestrator passes a running ``previously_selected`` list
   to ``distribute_in_block`` so that the min-gap constraint is
   respected across block boundaries.

3. **Sliding-window optimisation**: Cross-block checking uses a
   bisect-based sliding window over ``previously_selected`` so
   that only the relevant tail (positions within ``min_gap`` of
   the current block) is scanned.  This keeps the per-frame cost
   O(log R) instead of O(R) where R is total removals.

4. **Seed handling**: If ``config.seed`` is ``None`` the
   orchestrator generates a cryptographically random seed via
   ``secrets.randbelow`` and includes it in the output plan
   (Section 12.1).

5. **Strategy dispatch**: A simple ``if/elif`` routes to the
   correct distribution function.  Uniform strategy bypasses
   blocks entirely (it works on ``total_frames``).

## 2. Execution Flow

```
plan_removal(metadata, config)
  │
  ├─ 1. validate_metadata(metadata)
  ├─ 2. validate_config(config)
  ├─ 3. calculate removal_count = ceil(total * pct / 100)
  ├─ 4. validate_feasibility(total_frames, removal_count, min_gap)
  ├─ 5. resolve seed (use config.seed or generate)
  ├─ 6. create_adaptive_blocks(total_frames, block_size)
  ├─ 7. assign_quotas(blocks, removal_count)
  ├─ 8. update block.removals_assigned for debug output
  ├─ 9. dispatch strategy:
  │       uniform  → distribute_strategy_uniform(total, count, gap)
  │       distributed → distribute_strategy_distributed(blocks, quotas, gap, rng)
  │       random   → distribute_strategy_random(blocks, quotas, gap, rng)
  └─ 10. assemble FrameRemovalPlan
```

## 3. Module Interaction

```
┌──────────────────────────────────────────────────────────────┐
│                       Orchestrator                            │
│  planner.py — plan_removal()                                  │
├──────────────────────────────────────────────────────────────┤
│  Calls:                                                       │
│    validator.validate_metadata()                              │
│    validator.validate_config()                                │
│    validator.validate_feasibility()                           │
│    block_generator.create_adaptive_blocks()                   │
│    block_generator.assign_quotas()                            │
│    distribution.initialize_rng()                              │
│    distribution.distribute_strategy_*()                       │
│    distribution.distribute_in_block()                         │
│                                                               │
│  Creates:                                                     │
│    FrameRemovalPlan (assembled from results)                  │
└──────────────────────────────────────────────────────────────┘
```

## 4. Error Propagation

| Step | Error | Source |
|------|-------|--------|
| validate_metadata | ValidationError | Pydantic / validator |
| validate_config | ValidationError | validator |
| validate_feasibility | PlanningError | validator |
| distribute_in_block | PlanningError | distribution |
| distribute_strategy_uniform | PlanningError | distribution |

All errors propagate to the caller unmodified.  The orchestrator
does not catch, retry, or transform domain errors.

## 5. Determinism Guarantees

- ``initialize_rng(seed)`` with identical seeds always produces
  identical PRNG sequences.
- ``create_adaptive_blocks`` and ``assign_quotas`` are pure
  functions.
- ``distribute_strategy_uniform`` is fully deterministic (no RNG).
- ``distribute_strategy_distributed`` and ``distribute_strategy_random``
  use the seeded PRNG; same seed → same output.
- When ``seed=None``, ``secrets.randbelow`` generates a seed; the
  plan includes ``seed_used`` for reproducibility.

## 6. Cross-Block Min-Gap Fix

### Problem

The distribution engine's ``is_valid_position`` checked only
candidates within the same block.  Adjacent blocks could produce
removals with gap < min_gap at the boundary.

### Solution

``distribute_in_block`` now accepts an optional
``previously_selected`` parameter.  The orchestrator passes the
accumulated removal list from prior blocks so that each block's
candidate generation respects the global min-gap.

### Complexity

Without optimisation the check is O(block_size × R).  A
bisect-based sliding window reduces this to O(block_size × log R)
by only scanning the tail of ``previously_selected`` that falls
within ``min_gap`` of the current block.

## 7. Edge Cases

| Case | Behavior |
|------|----------|
| seed=None | Random seed generated, included in output |
| Single frame video | Returns [0] if feasible |
| Short video (< block_size) | Single block |
| 50% removal with min_gap=0 | Works — max removal |
| Infeasible constraints | PlanningError propagated |
| Invalid metadata/config | ValidationError propagated |

## 8. Specification References

- Section 9.1: High-level workflow
- Section 12.1: Seed usage
- Section 25.3: Min-gap enforcement
- Section 26.1: Main function pseudocode
- Section 16.3: Output constraints
- OQ-001: Rounding behaviour (ceiling)
