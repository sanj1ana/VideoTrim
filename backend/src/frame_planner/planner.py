"""Frame Planner orchestrator.

This module coordinates previously implemented components to produce
a deterministic ``FrameRemovalPlan``.  It contains NO planning algorithms
of its own — all business logic lives in the validator, block generator,
and distribution modules.

Workflow (per Specification Section 26.1):
    1. Validate inputs
    2. Check feasibility
    3. Initialize RNG
    4. Create adaptive blocks
    5. Assign quotas
    6. Distribute removals (strategy dispatch)
    7. Assemble and return plan
"""

from __future__ import annotations

import secrets

from .block_generator import assign_quotas, create_adaptive_blocks
from .distribution import (
    distribute_strategy_distributed,
    distribute_strategy_random,
    distribute_strategy_uniform,
    initialize_rng,
)
from .models import Block, FrameRemovalPlan, PlannerConfig, Strategy, VideoMetadata
from .validator import validate_config, validate_feasibility, validate_metadata


def plan_removal(
    metadata: VideoMetadata,
    config: PlannerConfig,
) -> FrameRemovalPlan:
    """Generate a deterministic frame removal plan.

    Orchestrates the full planning pipeline: validation, feasibility
    check, block generation, quota assignment, and strategy-based
    distribution.  The function is pure — it has no side effects and
    performs no I/O.

    Args:
        metadata: Video metadata from the Video Analyzer.
        config: Planner configuration from the user/API.

    Returns:
        A complete ``FrameRemovalPlan`` with sorted removal indices,
        block debug information, and all output fields populated.

    Raises:
        ValidationError: If metadata or config fail validation.
        PlanningError: If the requested removal is infeasible given
            the video length and min_gap constraint.

    Examples:
        >>> from frame_planner.models import VideoMetadata, PlannerConfig
        >>> meta = VideoMetadata(
        ...     total_frames=100, frame_rate=30.0,
        ...     duration_seconds=3.33, width=1920, height=1080,
        ...     codec="h264", format="mp4",
        ... )
        >>> cfg = PlannerConfig(removal_percentage=10.0, seed=42)
        >>> plan = plan_removal(meta, cfg)
        >>> plan.removal_count
        10
    """
    # ── Step 1: Validate inputs ────────────────────────────────────────
    validate_metadata(metadata)
    validate_config(config)

    # ── Step 2: Extract parameters ─────────────────────────────────────
    total_frames = metadata.total_frames
    removal_pct = config.removal_percentage
    block_size = config.block_size
    min_gap = config.min_gap
    strategy = config.strategy

    # Calculate removal count using ceiling (per OQ-001).
    removal_count = _calculate_removal_count(total_frames, removal_pct)

    # ── Step 3: Check feasibility ──────────────────────────────────────
    validate_feasibility(total_frames, removal_count, min_gap)

    # ── Step 4: Resolve seed ──────────────────────────────────────────
    # If seed is None, generate a random seed (Section 12.1).
    seed_used = config.seed if config.seed is not None else _generate_seed()

    # ── Step 5: Create adaptive blocks ─────────────────────────────────
    blocks = create_adaptive_blocks(total_frames, block_size)

    # ── Step 6: Assign quotas ──────────────────────────────────────────
    quotas = assign_quotas(blocks, removal_count)

    # Update block removals_assigned for debug output.
    for block, quota in zip(blocks, quotas, strict=False):
        block.removals_assigned = quota

    # ── Step 7: Distribute removals (strategy dispatch) ────────────────
    frames_to_remove = _dispatch_strategy(
        strategy=strategy,
        blocks=blocks,
        quotas=quotas,
        total_frames=total_frames,
        removal_count=removal_count,
        min_gap=min_gap,
        seed=seed_used,
    )

    # ── Step 8: Assemble plan ──────────────────────────────────────────
    actual_percentage = (len(frames_to_remove) / total_frames) * 100.0

    return FrameRemovalPlan(
        frames_to_remove=frames_to_remove,
        total_frames=total_frames,
        removal_count=len(frames_to_remove),
        actual_percentage=round(actual_percentage, 2),
        seed_used=seed_used,
        strategy_used=strategy.value,
        blocks=blocks,
    )


# ── Private helpers ────────────────────────────────────────────────────


def _calculate_removal_count(total_frames: int, removal_pct: float) -> int:
    """Calculate removal count using ceiling (per OQ-001).

    Args:
        total_frames: Total number of frames.
        removal_pct: Removal percentage (0.0 < pct <= 50.0).

    Returns:
        Number of frames to remove (at least 1).
    """
    import math

    return max(1, math.ceil(total_frames * removal_pct / 100))


def _generate_seed() -> int:
    """Generate a cryptographically random seed.

    Returns:
        A non-negative integer seed.
    """
    return secrets.randbelow(2**31)


def _dispatch_strategy(
    *,
    strategy: Strategy,
    blocks: list[Block],
    quotas: list[int],
    total_frames: int,
    removal_count: int,
    min_gap: int,
    seed: int,
) -> list[int]:
    """Route to the correct distribution function.

    Args:
        strategy: The selected distribution strategy.
        blocks: Adaptive blocks.
        quotas: Per-block removal quotas.
        total_frames: Total number of frames.
        removal_count: Total removals needed.
        min_gap: Minimum gap between removals.
        seed: Deterministic seed.

    Returns:
        Sorted list of frame indices to remove.
    """
    if strategy == Strategy.UNIFORM:
        # Uniform strategy ignores blocks — it works on total_frames.
        return distribute_strategy_uniform(total_frames, removal_count, min_gap)

    # Both distributed and random use block-based distribution.
    rng = initialize_rng(seed)

    if strategy == Strategy.DISTRIBUTED:
        return distribute_strategy_distributed(blocks, quotas, min_gap, rng)

    # strategy == Strategy.RANDOM
    return distribute_strategy_random(blocks, quotas, min_gap, rng)
