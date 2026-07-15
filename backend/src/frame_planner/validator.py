"""Input validation and feasibility checking for the Frame Planner.

Validates video metadata and planner configuration, including cross-field
constraints that Pydantic cannot express at the field level.  Also provides
feasibility checks that determine whether a requested removal plan is
physically possible given the video length and min_gap constraint.
"""

from __future__ import annotations

import math

from .errors import PlanningError, ValidationError
from .models import PlannerConfig, VideoMetadata


def calculate_max_removals(total_frames: int, min_gap: int) -> int:
    """Calculate the maximum number of frames that can be removed.

    With a min_gap of *g* between consecutive removals, each removal
    effectively occupies ``1 + g`` frame slots.  The first removal
    occupies slot 0, the next at ``1 + g``, etc.

    Args:
        total_frames: Total number of frames in the video.
        min_gap: Minimum number of frames between consecutive removals.

    Returns:
        The maximum number of frames that can be removed.
    """
    if min_gap == 0:
        return total_frames
    return math.ceil(total_frames / (min_gap + 1))


def validate_metadata(metadata: VideoMetadata) -> None:
    """Validate video metadata for planner-specific constraints.

    Pydantic already enforces field-level constraints (positive values,
    non-empty strings).  This function performs additional semantic checks
    that depend on the combination of multiple fields.

    Args:
        metadata: The video metadata to validate.

    Raises:
        ValidationError: If metadata violates a planner constraint.
    """
    # total_frames must be > 0 — already enforced by Pydantic gt=0,
    # but we guard against bypass via model_construct().
    if metadata.total_frames <= 0:
        raise ValidationError(
            f"Video has no frames - total_frames={metadata.total_frames}"
        )


def validate_config(config: PlannerConfig) -> None:
    """Validate planner configuration for cross-field constraints.

    Args:
        config: The planner configuration to validate.

    Raises:
        ValidationError: If configuration violates a constraint.
    """
    if config.min_gap >= config.block_size:
        raise ValidationError(
            "min_gap must be less than block_size "
            f"- min_gap={config.min_gap}, block_size={config.block_size}"
        )


def validate_feasibility(
    total_frames: int,
    removal_count: int,
    min_gap: int,
) -> None:
    """Check whether the requested removal is physically possible.

    Args:
        total_frames: Total number of frames in the video.
        removal_count: Number of frames the planner intends to remove.
        min_gap: Minimum frames between consecutive removals.

    Raises:
        PlanningError: If the removal request is infeasible.
    """
    if total_frames < min_gap + 1:
        raise PlanningError(
            "Video too short for min_gap "
            f"- total_frames={total_frames}, min_gap={min_gap}"
        )

    max_possible = calculate_max_removals(total_frames, min_gap)
    if removal_count > max_possible:
        raise PlanningError(
            "Cannot remove requested frames given min_gap "
            f"- requested={removal_count}, max_possible={max_possible}, "
            f"min_gap={min_gap}"
        )
