"""Adaptive block generator for the Frame Planner.

This module is responsible ONLY for generating adaptive planning blocks
based on validated inputs. It does NOT decide which frames to remove.
It only determines block boundaries and capacities.

The generator is deterministic, pure, stateless, and uses no external
dependencies beyond the Python standard library.
"""

from __future__ import annotations

import math

from .models import Block


def create_adaptive_blocks(total_frames: int, block_size: int) -> list[Block]:
    """Create adaptive planning blocks for a video.

    Divides the video into balanced logical regions based on the
    requested block size. For videos shorter than 2 * block_size,
    a single block covering the entire video is returned.

    The algorithm ensures:
    - Complete coverage of all frames (no gaps)
    - No overlapping blocks
    - Blocks are ordered by start_frame
    - Remainder frames are distributed across the first blocks
    - Deterministic output for identical inputs

    Args:
        total_frames: Total number of frames in the video.
            Must be a positive integer.
        block_size: Base block size in frames.
            Must be a positive integer.

    Returns:
        A list of Block objects representing the adaptive blocks.
        Each block has start_frame (inclusive), end_frame (exclusive),
        frame_count, and removals_assigned (initialized to 0).

    Raises:
        ValueError: If total_frames <= 0 or block_size <= 0.

    Examples:
        >>> blocks = create_adaptive_blocks(100, 30)
        >>> len(blocks)
        4
        >>> blocks[0].frame_count
        25

        >>> blocks = create_adaptive_blocks(20, 30)
        >>> len(blocks)
        1
        >>> blocks[0].frame_count
        20
    """
    if total_frames <= 0:
        raise ValueError(f"total_frames must be positive, got {total_frames}")
    if block_size <= 0:
        raise ValueError(f"block_size must be positive, got {block_size}")

    # Calculate number of blocks
    num_blocks = math.ceil(total_frames / block_size)

    # Short video handling (Section 14.5): single block
    if num_blocks < 2:
        return [
            Block(
                start_frame=0,
                end_frame=total_frames,
                frame_count=total_frames,
                removals_assigned=0,
            )
        ]

    # Adaptive block size adjustment (Section 14.3)
    # Distribute remainder frames across first blocks
    base_size = total_frames // num_blocks
    remainder = total_frames % num_blocks

    blocks: list[Block] = []
    start = 0
    for i in range(num_blocks):
        size = base_size + (1 if i < remainder else 0)
        blocks.append(
            Block(
                start_frame=start,
                end_frame=start + size,
                frame_count=size,
                removals_assigned=0,
            )
        )
        start += size

    return blocks


def assign_quotas(
    blocks: list[Block],
    total_removals: int,
) -> list[int]:
    """Assign removal quotas to blocks proportionally.

    Calculates proportional removal quotas for each block based on
    their frame counts, then adjusts for rounding errors to ensure
    the sum of quotas equals total_removals.

    The algorithm ensures:
    - Quotas are proportional to block sizes
    - Sum of quotas equals total_removals exactly
    - No block has a negative quota (clamped to 0)
    - Deterministic output for identical inputs

    Args:
        blocks: List of Block objects with frame_count set.
            Must not be empty.
        total_removals: Total number of frames to remove.
            Must be a non-negative integer.

    Returns:
        A list of integers representing the removal quota for each block.
        The list has the same length as blocks, and the sum equals
        total_removals.

    Raises:
        ValueError: If blocks is empty or total_removals < 0.

    Examples:
        >>> blocks = create_adaptive_blocks(100, 30)
        >>> quotas = assign_quotas(blocks, 10)
        >>> sum(quotas)
        10
    """
    if not blocks:
        raise ValueError("blocks list must not be empty")
    if total_removals < 0:
        raise ValueError(f"total_removals must be non-negative, got {total_removals}")

    total_frames = sum(b.frame_count for b in blocks)
    if total_frames == 0:
        return [0] * len(blocks)

    # Calculate proportional quotas
    quotas: list[int] = []
    for block in blocks:
        quota = round(total_removals * (block.frame_count / total_frames))
        quotas.append(quota)

    # Adjust for rounding errors (Section 26.3)
    # Clamp to minimum 0 to prevent negative quotas
    diff = total_removals - sum(quotas)
    for i in range(abs(diff)):
        if diff > 0:
            quotas[i] += 1
        elif quotas[i] > 0:
            quotas[i] -= 1

    return quotas
