# Task 3: Adaptive Block Generator — Algorithm Notes

## 1. Design Rationale

The Adaptive Block Generator divides a video into balanced logical regions
for frame removal planning. The design follows the approved specification
(Sections 14.2–14.4 and Pseudocode 26.2–26.3) exactly.

### Key Design Decisions

1. **Adaptive sizing**: Blocks are sized to be approximately equal,
   with remainder frames distributed across the first blocks. This
   prevents edge effects where the last block is very small.

2. **Single-block optimization**: Videos shorter than 2 × block_size
   use a single block covering the entire video. This handles short
   videos gracefully without unnecessary subdivision.

3. **Proportional quotas**: Removal quotas are assigned proportionally
   to block frame counts, with rounding adjustment to ensure the sum
   equals total_removals exactly.

4. **No negative quotas**: The rounding adjustment clamps quotas to ≥ 0
   to prevent invalid negative values.

## 2. Why the Implementation Follows the Approved Specification

The implementation directly maps to the pseudocode in Sections 26.2
and 26.3 of the specification:

### create_adaptive_blocks (Section 26.2)

```
Specification pseudocode:
  num_blocks = ceil(total_frames / block_size)
  if num_blocks < 2:
      return [Block(0, total_frames)]
  base_size = total_frames / num_blocks
  remainder = total_frames % num_blocks
  # distribute remainder to first blocks

Implementation:
  - Uses math.ceil for num_blocks
  - Uses integer division (//) for base_size
  - Uses modulo (%) for remainder
  - Adds +1 to first `remainder` blocks
```

### assign_quotas (Section 26.3)

```
Specification pseudocode:
  quota = round(total_removals * (block.frame_count / total_frames))
  # adjust rounding diff, clamp to ≥ 0

Implementation:
  - Uses round() for proportional quotas
  - Distributes positive diff to first blocks
  - Distributes negative diff from blocks with quota > 0
```

## 3. Complexity Analysis

### Time Complexity

- **create_adaptive_blocks**: O(N/B) where N = total_frames,
  B = block_size. This is the number of blocks created.
  In the worst case (B=1), this is O(N).

- **assign_quotas**: O(N/B) for quota calculation, plus O(D) for
  rounding adjustment where D = |diff|. Since D < N/B typically,
  total is O(N/B).

- **Overall**: O(N/B) per planning operation.

### Space Complexity

- **create_adaptive_blocks**: O(N/B) for the list of Block objects.
  Each Block stores 4 integers (start_frame, end_frame, frame_count,
  removals_assigned).

- **assign_quotas**: O(N/B) for the list of quota integers.

- **Overall**: O(N/B) memory for blocks and quotas.

## 4. Memory Characteristics

- Block objects are lightweight (4 integers each).
- For 1M frames with block_size=30: ~33,334 blocks ≈ 1.3 MB.
- For 10M frames with block_size=30: ~333,334 blocks ≈ 13 MB.
- Memory scales linearly with total_frames / block_size.

## 5. Trade-offs

### Accepted Trade-offs

1. **Simplicity over optimization**: The algorithm is straightforward
   and easy to verify. More complex algorithms (e.g., binary search
   for optimal block boundaries) would add complexity without
   meaningful performance improvement.

2. **Integer arithmetic**: Using integer division and modulo avoids
   floating-point precision issues. The remainder distribution ensures
   exact frame coverage.

3. **Clamping vs. redistribution**: When rounding produces negative
   quotas, we clamp to 0 rather than redistributing. This is simpler
   and matches the specification.

### Rejected Alternatives

1. **Fixed-size blocks**: Rejected because they cause edge effects
   (last block may be very small) and don't adapt to video length.

2. **Binary search for block boundaries**: Rejected as unnecessary
   complexity. The linear algorithm is O(N/B) which is already
   efficient for typical use cases.

3. **Floating-point quota calculation**: Rejected because integer
   arithmetic avoids precision issues and is deterministic across
   platforms.

4. **Redistributing negative quotas**: Rejected because clamping is
   simpler and the specification explicitly calls for it.

## 6. Assumptions

1. **Input is validated**: The generator assumes total_frames > 0
   and block_size > 0. Input validation is handled by Task 2.

2. **Blocks are immutable after creation**: The generator returns
   new Block objects. Modifying blocks after creation is the
   responsibility of downstream components.

3. **No threading concerns**: The generator is pure and stateless.
   It can be called concurrently without synchronization.

4. **Integer arithmetic is sufficient**: Frame counts and block
   sizes are integers. No floating-point precision is needed for
   block boundary calculation.

## 7. Future Extension Points

1. **Custom block strategies**: The generator could be extended to
   support alternative block creation strategies (e.g., scene-based
   blocks, content-aware blocks).

2. **Block metadata**: Additional metadata could be attached to
   blocks (e.g., scene boundaries, motion complexity).

3. **Parallel block creation**: For very large videos, block
   creation could be parallelized across multiple threads.

4. **Streaming block generation**: For memory-constrained
   environments, blocks could be generated on-demand rather than
   all at once.

## 8. Specification References

- Section 14.1: Why Adaptive Blocks
- Section 14.2: Adaptive Block Algorithm
- Section 14.3: Block Size Adjustment
- Section 14.4: Block Quota Assignment
- Section 14.5: Short Video Handling
- Section 19.8: Exact Division (edge case)
- Section 19.9: Uneven Division (edge case)
- Section 19.10: Single Block (edge case)
- Section 26.2: Block Creation (pseudocode)
- Section 26.3: Quota Assignment (pseudocode)
