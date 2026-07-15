"""Core data models for the Frame Planner.

These Pydantic models define the input, internal, and output structures
used by the Frame Planner pipeline component.
"""

from enum import StrEnum

from pydantic import BaseModel, Field


class Strategy(StrEnum):
    """Frame removal distribution strategy.

    Attributes:
        DISTRIBUTED: Spread removals evenly across blocks.
        RANDOM: Random distribution within blocks using seeded PRNG.
        UNIFORM: Fixed interval between removals globally.
    """

    DISTRIBUTED = "distributed"
    RANDOM = "random"
    UNIFORM = "uniform"


class VideoMetadata(BaseModel):
    """Input video metadata received from the Video Analyzer.

    All fields are required and must represent a valid video.

    Attributes:
        total_frames: Total number of frames in the video (must be > 0).
        frame_rate: Frames per second (must be > 0).
        duration_seconds: Video duration in seconds (must be > 0).
        width: Video width in pixels.
        height: Video height in pixels.
        codec: Video codec identifier.
        format: Video container format.
    """

    total_frames: int = Field(
        ...,
        gt=0,
        description="Total number of frames in the video.",
    )
    frame_rate: float = Field(
        ...,
        gt=0,
        description="Frames per second.",
    )
    duration_seconds: float = Field(
        ...,
        gt=0,
        description="Video duration in seconds.",
    )
    width: int = Field(
        ...,
        gt=0,
        description="Video width in pixels.",
    )
    height: int = Field(
        ...,
        gt=0,
        description="Video height in pixels.",
    )
    codec: str = Field(
        ...,
        min_length=1,
        description="Video codec identifier.",
    )
    format: str = Field(
        ...,
        min_length=1,
        description="Video container format.",
    )


class PlannerConfig(BaseModel):
    """Frame Planner configuration parameters.

    Attributes:
        removal_percentage: Percentage of frames to remove (0.0 < value <= 50.0).
        seed: Random seed for deterministic behavior. None generates a random seed.
        block_size: Base block size in frames (>= 1).
        min_gap: Minimum frames between removals (>= 0).
        strategy: Distribution strategy for removal placement.
    """

    removal_percentage: float = Field(
        ...,
        gt=0.0,
        le=50.0,
        description="Percentage of frames to remove.",
    )
    seed: int | None = Field(
        default=None,
        ge=0,
        description="Random seed for deterministic behavior.",
    )
    block_size: int = Field(
        default=30,
        ge=1,
        description="Base block size in frames.",
    )
    min_gap: int = Field(
        default=1,
        ge=0,
        description="Minimum frames between removals.",
    )
    strategy: Strategy = Field(
        default=Strategy.DISTRIBUTED,
        description="Distribution strategy for removal placement.",
    )


class Block(BaseModel):
    """Represents a contiguous segment of frames in the video.

    Attributes:
        start_frame: Block start frame index (inclusive).
        end_frame: Block end frame index (exclusive).
        frame_count: Number of frames in this block.
        removals_assigned: Number of removals assigned to this block.
    """

    start_frame: int = Field(
        ...,
        ge=0,
        description="Block start frame index (inclusive).",
    )
    end_frame: int = Field(
        ...,
        gt=0,
        description="Block end frame index (exclusive).",
    )
    frame_count: int = Field(
        ...,
        ge=0,
        description="Number of frames in this block.",
    )
    removals_assigned: int = Field(
        ...,
        ge=0,
        description="Number of removals assigned to this block.",
    )


class FrameRemovalPlan(BaseModel):
    """Output frame removal plan produced by the Frame Planner.

    Attributes:
        frames_to_remove: Sorted list of frame indices to remove.
        total_frames: Original total frame count.
        removal_count: Number of frames to remove.
        actual_percentage: Actual removal percentage achieved.
        seed_used: Seed used for randomization.
        strategy_used: Strategy used for distribution.
        blocks: Block information for debugging.
    """

    frames_to_remove: list[int] = Field(
        ...,
        description="Sorted list of frame indices to remove.",
    )
    total_frames: int = Field(
        ...,
        gt=0,
        description="Original total frame count.",
    )
    removal_count: int = Field(
        ...,
        ge=0,
        description="Number of frames to remove.",
    )
    actual_percentage: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Actual removal percentage achieved.",
    )
    seed_used: int = Field(
        ...,
        ge=0,
        description="Seed used for randomization.",
    )
    strategy_used: str = Field(
        ...,
        description="Strategy used for distribution.",
    )
    blocks: list[Block] = Field(
        default_factory=list,
        description="Block information for debugging.",
    )
