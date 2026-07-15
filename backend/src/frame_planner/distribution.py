"""Distribution Strategy Engine for the Frame Planner.

This module implements three removal distribution strategies:
  - **distributed**: Spread removals evenly across blocks.
  - **random**: Random distribution within blocks using a seeded PRNG.
  - **uniform**: Fixed interval between removals globally.

All functions are pure and stateless. The module uses only the Python
standard library (``random`` module for deterministic PRNG).
"""

from __future__ import annotations

import random

from .errors import PlanningError
from .models import Block

# Maximum retry attempts per block (Section 15.2).
MAX_RETRIES_PER_BLOCK: int = 100
# Maximum total retry attempts across all blocks (Section 15.2).
MAX_RETRIES_TOTAL: int = 1000


# ── PRNG ────────────────────────────────────────────────────────────────


def initialize_rng(seed: int) -> random.Random:
    """Create a deterministic pseudo-random number generator.

    Uses Python's ``random.Random`` (Mersenne Twister) seeded with the
    given value.  Identical seeds always produce identical sequences.

    Args:
        seed: Non-negative integer seed.

    Returns:
        A seeded ``random.Random`` instance.

    Raises:
        ValueError: If seed is negative.
    """
    if seed < 0:
        raise ValueError(f"seed must be non-negative, got {seed}")
    return random.Random(seed)


# ── Min-Gap Validation ──────────────────────────────────────────────────


def is_valid_position(
    position: int,
    existing_positions: list[int],
    min_gap: int,
) -> bool:
    """Check whether *position* respects the min-gap constraint.

    Args:
        position: Candidate frame index.
        existing_positions: Already-selected frame indices (sorted).
        min_gap: Minimum required frames between any two removals.

    Returns:
        ``True`` if *position* is at least ``min_gap`` frames away from
        every entry in *existing_positions*.
    """
    for existing in existing_positions:
        if abs(position - existing) <= min_gap:
            return False
    return True


def _is_valid_with_recent(
    position: int,
    recent_prev: list[int],
    local_candidates: list[int],
    min_gap: int,
) -> bool:
    """Check *position* against recent previous selections and local candidates.

    *recent_prev* contains the tail of previously-selected positions
    (from earlier blocks) that are within ``min_gap`` of the current
    block.  Combined with *local_candidates* (positions already chosen
    in the current block), this is equivalent to checking the full
    ``previously_selected + candidates`` list — but faster because
    only the relevant window is scanned.

    Args:
        position: Candidate frame index.
        recent_prev: Recent previously-selected positions (sorted).
        local_candidates: Positions chosen in current block (sorted).
        min_gap: Required minimum gap.

    Returns:
        ``True`` if *position* satisfies the min-gap constraint.
    """
    for existing in recent_prev:
        if abs(position - existing) <= min_gap:
            return False
    for existing in local_candidates:
        if abs(position - existing) <= min_gap:
            return False
    return True


# ── Block-Level Distribution ────────────────────────────────────────────


def distribute_in_block(
    block: Block,
    quota: int,
    min_gap: int,
    rng: random.Random,
    previously_selected: list[int] | None = None,
) -> list[int]:
    """Select frame positions within a single block.

    Generates valid candidate positions (respecting ``min_gap``) inside
    the block, then samples *quota* of them using *rng*.

    When *previously_selected* is provided (positions from earlier
    blocks), candidates are additionally filtered against those
    positions so that the global min-gap constraint is maintained
    across block boundaries.  Uses a sliding-window optimisation so
    only the relevant tail of *previously_selected* is checked per
    frame (O(block_size * log R) rather than O(block_size * R)).

    Args:
        block: The block to distribute removals in.
        quota: Number of frames to remove from this block.
        min_gap: Minimum gap between any two removals.
        rng: Seeded PRNG instance.
        previously_selected: Frame indices already selected in prior
            blocks.  Used to enforce global min-gap across blocks.

    Returns:
        Sorted list of frame indices selected for removal.

    Raises:
        PlanningError: If the block cannot satisfy the quota given
            the min-gap constraint after exhausting retries.
    """
    if quota == 0:
        return []

    prev = previously_selected if previously_selected else []

    candidates: list[int] = []

    if not prev:
        # Fast-path: no previous selections — original behaviour.
        for frame in range(block.start_frame, block.end_frame):
            if is_valid_position(frame, candidates, min_gap):
                candidates.append(frame)
    else:
        # Sliding-window: only the tail of *prev* within min_gap of
        # the current block start can affect candidates.
        import bisect

        window_start = bisect.bisect_left(prev, block.start_frame - min_gap)
        recent_prev = list(prev[window_start:])
        # *recent_prev* grows as we add candidates; it stays sorted.
        for frame in range(block.start_frame, block.end_frame):
            if _is_valid_with_recent(frame, recent_prev, candidates, min_gap):
                candidates.append(frame)
                recent_prev.append(frame)

    if len(candidates) < quota:
        raise PlanningError(
            "Block cannot satisfy constraints "
            f"- block=[{block.start_frame}, {block.end_frame}), "
            f"quota={quota}, candidates={len(candidates)}, "
            f"min_gap={min_gap}"
        )

    selected = sorted(rng.sample(candidates, quota))
    return selected


# ── Distributed Strategy ────────────────────────────────────────────────


def distribute_strategy_distributed(
    blocks: list[Block],
    quotas: list[int],
    min_gap: int,
    rng: random.Random,
) -> list[int]:
    """Distributed strategy — even spread across blocks.

    Distributes removals evenly across blocks proportional to their
    frame counts, then selects positions within each block using the
    seeded PRNG.  Global min-gap is enforced across block boundaries.

    Args:
        blocks: List of blocks (with frame_count set).
        quotas: Removal quota per block (same length as *blocks*).
        min_gap: Minimum gap between removals.
        rng: Seeded PRNG.

    Returns:
        Sorted list of all selected frame indices.
    """
    all_removals: list[int] = []
    for block, quota in zip(blocks, quotas, strict=False):
        removals = distribute_in_block(
            block,
            quota,
            min_gap,
            rng,
            previously_selected=all_removals,
        )
        all_removals.extend(removals)
    return sorted(all_removals)


# ── Random Strategy ─────────────────────────────────────────────────────


def distribute_strategy_random(
    blocks: list[Block],
    quotas: list[int],
    min_gap: int,
    rng: random.Random,
) -> list[int]:
    """Random strategy — random positions within each block.

    Uses the seeded PRNG to select random frame positions within each
    block, subject to the min-gap constraint.  Global min-gap is
    enforced across block boundaries.

    Args:
        blocks: List of blocks.
        quotas: Removal quota per block (same length as *blocks*).
        min_gap: Minimum gap between removals.
        rng: Seeded PRNG.

    Returns:
        Sorted list of all selected frame indices.
    """
    all_removals: list[int] = []
    for block, quota in zip(blocks, quotas, strict=False):
        removals = distribute_in_block(
            block,
            quota,
            min_gap,
            rng,
            previously_selected=all_removals,
        )
        all_removals.extend(removals)
    return sorted(all_removals)


# ── Uniform Strategy ────────────────────────────────────────────────────


def distribute_strategy_uniform(
    total_frames: int,
    removal_count: int,
    min_gap: int,
) -> list[int]:
    """Uniform strategy — fixed interval between removals.

    Calculates ``interval = total_frames // removal_count`` and selects
    frames at regular intervals starting from ``interval // 2``
    (midpoint of each interval) to avoid edge bias.

    Args:
        total_frames: Total number of frames in the video.
        removal_count: Number of frames to remove.
        min_gap: Minimum gap between removals.

    Returns:
        Sorted list of frame indices selected for removal.

    Raises:
        ValueError: If *total_frames* or *removal_count* is invalid.
        PlanningError: If the uniform placement violates the min-gap
            constraint or cannot satisfy the removal count.
    """
    if total_frames <= 0:
        raise ValueError(f"total_frames must be positive, got {total_frames}")
    if removal_count < 0:
        raise ValueError(f"removal_count must be non-negative, got {removal_count}")
    if removal_count == 0:
        return []

    # Interval between removals (floor division per OQ-007).
    interval = total_frames // removal_count

    # Start at the midpoint of the first interval to avoid edge bias.
    start = interval // 2

    selected: list[int] = []
    pos = start
    for _ in range(removal_count):
        if pos >= total_frames:
            break
        if is_valid_position(pos, selected, min_gap):
            selected.append(pos)
        else:
            # Find the next valid position.
            pos += 1
            while pos < total_frames and not is_valid_position(pos, selected, min_gap):
                pos += 1
            if pos < total_frames:
                selected.append(pos)
        pos += interval

    if len(selected) < removal_count:
        raise PlanningError(
            "Uniform strategy cannot satisfy constraints "
            f"- requested={removal_count}, placed={len(selected)}, "
            f"total_frames={total_frames}, min_gap={min_gap}"
        )

    return sorted(selected)
