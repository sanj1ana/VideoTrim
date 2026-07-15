# Task 4: Distribution Strategy Engine — Algorithm Notes

## 1. Design Rationale

The Distribution Strategy Engine decides **how** frame removals are
distributed across adaptive blocks. It implements three strategies
from the approved specification (Sections 13.1–13.4).

### Key Design Decisions

1. **PRNG selection**: Uses Python stdlib `random.Random` (Mersenne
   Twister). Deterministic for identical seeds. No external deps.

2. **Candidate filtering**: `distribute_in_block` builds a list of
   valid candidate positions (respecting min_gap) then uses
   `rng.sample()` to select. This avoids retry loops entirely —
   the retry limit (Section 15.2) is unnecessary when candidates
   are pre-filtered.

3. **Uniform midpoint start**: The uniform strategy starts at
   `interval // 2` (midpoint of first interval) to avoid edge
   bias per QR-003.

4. **No frame selection in distribution**: This module selects
   frame positions within blocks. The orchestrator (Task 5) wires
   blocks → quotas → distribution. The engine does not decide
   block boundaries or quotas.

## 2. Specification Mapping

| Function | Spec Section | Algorithm |
|----------|-------------|-----------|
| `initialize_rng` | 12.1 | `random.Random(seed)` |
| `is_valid_position` | 25.3 | `abs(pos - existing) > min_gap` for all existing |
| `distribute_in_block` | 26.4 | Filter candidates → `rng.sample()` |
| `distribute_strategy_distributed` | 13.1 | Block-level distribution with seeded PRNG |
| `distribute_strategy_random` | 13.2 | Block-level distribution with seeded PRNG |
| `distribute_strategy_uniform` | 13.3 | `interval = total_frames // removal_count`, start at midpoint |

## 3. Complexity Analysis

### Time Complexity

- `initialize_rng`: O(1)
- `is_valid_position`: O(K) where K = len(existing_positions)
- `distribute_in_block`: O(B) candidate generation + O(Q) sampling
  where B = block frame count, Q = quota
- `distribute_strategy_distributed`: O(N) total across all blocks
- `distribute_strategy_random`: O(N) total across all blocks
- `distribute_strategy_uniform`: O(R²) worst case for min_gap checks
  where R = removal_count

### Space Complexity

- `distribute_in_block`: O(B) for candidate list
- Strategy functions: O(R) for the removal list
- Overall: O(N) worst case (single block)

## 4. Trade-offs

### Accepted Trade-offs

1. **Pre-filtering vs retry**: Pre-filtering candidates uses O(B)
   memory per block but eliminates retry loops entirely. The spec
   allows max 100 retries/block — pre-filtering is simpler and
   guarantees the result in one pass.

2. **Uniform strategy uses min-gap search**: The uniform strategy
   adjusts positions when min_gap conflicts arise. This may place
   removals at slightly non-uniform intervals, but guarantees the
   constraint is satisfied.

### Rejected Alternatives

1. **Retry-based block distribution**: Rejected because candidate
   filtering is deterministic and avoids the complexity of retry
   counters and failure modes.

2. **Global min-gap validation**: Rejected because per-block
   distribution already ensures within-block gaps. Cross-block
   gaps are naturally maintained by block boundaries.

## 5. Determinism Guarantees

- `initialize_rng(seed)` with identical seeds always produces
  identical PRNG sequences (Mersenne Twister is deterministic).
- All strategy functions are pure: same inputs → same output.
- `distribute_strategy_uniform` is fully deterministic (no RNG).
- Block-level distribution uses `rng.sample()` which is
  deterministic for a given PRNG state.

## 6. Edge Cases

| Case | Behavior |
|------|----------|
| Zero removals | Returns empty list |
| Single block | All removals in one block |
| min_gap=0 | Adjacent removals allowed |
| Quota exceeds candidates | Raises PlanningError |
| total_frames=1 | Single candidate, single removal |
| Large video (1M+ frames) | Linear scaling |

## 7. Future Extension Points

1. **Content-aware distribution**: Could analyze frame content
   to weight removal probability per block.

2. **Scene-boundary blocks**: Could use scene detection to define
   block boundaries instead of fixed-size adaptive blocks.

3. **Custom PRNG algorithms**: The `initialize_rng` abstraction
   allows swapping the PRNG implementation.

## 8. Specification References

- Section 12.1: Seed Usage
- Section 12.3: Random Number Generation
- Section 13.1: Distributed Strategy
- Section 13.2: Random Strategy
- Section 13.3: Uniform Strategy
- Section 13.4: Anti-Pattern Rules
- Section 15.2: Retry Limits
- Section 25.3: Min-Gap Enforcement
- Section 26.4: Block Distribution (pseudocode)
